from datetime import date, timedelta
from decimal import Decimal
from sqlalchemy import select
from .models import (
    Expense,
    Refund,
    Stipend,
    SavingsTransaction,
    Subscription,
    Occurrence,
    Settings,
    Trip,
)

START = date(2026, 11, 1)
ZERO = Decimal("0.00")


def month(d):
    return d.replace(day=1)


def shift(d, n=1):
    y, m = divmod(d.year * 12 + d.month - 1 + n, 12)
    return date(y, m + 1, 1)


def months(first, end):
    d = month(first)
    while d < end:
        yield d
        d = shift(d)


def record(obj):
    return {c.name: getattr(obj, c.name) for c in obj.__table__.columns}


def settings(db):
    obj = db.get(Settings, 1)
    if not obj:
        obj = Settings(id=1)
        db.add(obj)
        db.flush()
    return obj


def expense_rows(db):
    refunds = {}
    for r in db.scalars(select(Refund)):
        refunds.setdefault(r.expense_id, []).append(record(r))
    rows = []
    for e in db.scalars(
        select(Expense).order_by(Expense.date.desc(), Expense.id.desc())
    ):
        rs = refunds.get(e.id, [])
        refunded = sum((r["amount"] for r in rs), ZERO)
        rows.append(
            {
                **record(e),
                "trip_name": db.get(Trip, e.trip_id).name if e.trip_id else None,
                "refunds": rs,
                "refunded_amount": refunded,
                "net_amount": e.amount - refunded,
            }
        )
    return rows


def week_start(day):
    return day - timedelta(days=day.weekday())


def weekly(rows, monday):
    sunday = monday + timedelta(days=6)
    first_tracked_day = max(monday, START)
    return {
        "start": monday,
        "end": sunday,
        "spending": sum(
            (r["net_amount"] for r in rows if first_tracked_day <= r["date"] <= sunday),
            ZERO,
        ),
    }


def weeks_in_month(rows, m, as_of):
    monday = week_start(m)
    end = min(shift(m) - timedelta(days=1), week_start(as_of))
    while monday <= end:
        yield weekly(rows, monday)
        monday += timedelta(days=7)


def monthly(db, m, rows=None):
    m = month(m)
    s = db.scalar(
        select(Stipend).where(
            Stipend.earning_month == shift(m, -1), Stipend.confirmed.is_(True)
        )
    )
    budget = s.received_amount if s else ZERO
    rows = expense_rows(db) if rows is None else rows
    selected = [r for r in rows if month(r["date"]) == m and r["date"] >= START]
    spent = sum((r["net_amount"] for r in selected), ZERO)
    cats = {}
    for r in selected:
        cats[r["category"]] = cats.get(r["category"], ZERO) + r["net_amount"]
    return {
        "month": m.isoformat()[:7],
        "budget": budget,
        "spending": spent,
        "remaining": budget - spent,
        "savings": budget - spent,
        "savings_available_on": shift(m).isoformat(),
        "stipend_pending": not bool(s),
        "usage_percent": spent / budget * 100
        if budget
        else (Decimal(100) if spent else ZERO),
        "categories": [{"name": k, "value": v} for k, v in cats.items()],
    }


def completed(db, as_of, rows=None):
    rows = expense_rows(db) if rows is None else rows
    return sum(
        (monthly(db, m, rows)["savings"] for m in months(START, month(as_of))), ZERO
    )


def ledger(db):
    rows = expense_rows(db)
    txs = list(
        db.scalars(
            select(SavingsTransaction).order_by(
                SavingsTransaction.date, SavingsTransaction.id
            )
        )
    )
    credits = ZERO
    result = []
    for t in txs:
        credits += t.amount if t.type == "credit" else -t.amount
        result.append(
            {
                **record(t),
                "trip_name": db.get(Trip, t.trip_id).name if t.trip_id else None,
                "running_balance": completed(db, t.date, rows) + credits,
            }
        )
    return result


def savings_summary(db, today):
    rows = expense_rows(db)
    history = [monthly(db, m, rows) for m in months(START, month(today))]
    transactions = list(
        db.scalars(select(SavingsTransaction).where(SavingsTransaction.date <= today))
    )
    credits = sum((t.amount for t in transactions if t.type == "credit"), ZERO)
    debits = sum((t.amount for t in transactions if t.type == "debit"), ZERO)
    monthly_total = sum((r["savings"] for r in history), ZERO)
    current = monthly(db, max(today, START), rows)
    # Savings goals are guidance, never a second deduction or transfer.
    # Only completed months enter the available balance; derive them once from source records.
    return {
        "accumulated": monthly_total + credits - debits,
        "projected": current["savings"] if today >= START else ZERO,
        "completed_month_savings": monthly_total,
        "ledger_credits": credits,
        "ledger_debits": debits,
        "current_month": current,
        "history": history,
    }


def billing_interval_days(sub):
    return sub.billing_months * 30


def first_charge_date(sub):
    return sub.first_billing_date or sub.start_date + timedelta(days=billing_interval_days(sub))


def renewal_dates(sub, through):
    """Fixed-length intervals beginning on the first scheduled charge."""
    due = first_charge_date(sub)
    interval = timedelta(days=billing_interval_days(sub))
    while due <= through:
        if due >= START:
            yield due
        due += interval


def process_subscriptions(db, today):
    count = 0
    for sub in db.scalars(select(Subscription)):
        existing = {
            o.billing_date: o.state
            for o in db.scalars(
                select(Occurrence).where(Occurrence.subscription_id == sub.id)
            )
        }
        # Preserve previously processed history when moving from calendar-month billing.
        # Never fill a new 30-day occurrence into an already processed historical period.
        first_due = first_charge_date(sub)
        processed_through = max(existing, default=first_due - timedelta(days=1))
        initial_paid = (
            sub.start_date < first_due
            and existing.get(sub.start_date) in ("generated", "deleted")
        )
        for d in renewal_dates(sub, today):
            if d in existing or d <= processed_through:
                continue
            e = None
            within_cycle = not sub.one_cycle or (d == first_due and not initial_paid)
            if sub.status == "active" and within_cycle:
                e = Expense(
                    amount=sub.amount,
                    date=d,
                    category=sub.category,
                    subcategory=sub.subcategory,
                    payment_method=sub.payment_method,
                    notes=sub.name,
                    subscription_id=sub.id,
                )
                db.add(e)
                db.flush()
                count += 1
            db.add(
                Occurrence(
                    subscription_id=sub.id,
                    billing_date=d,
                    state="generated" if e else "skipped",
                    expense_id=e.id if e else None,
                )
            )
    db.flush()
    return count


def next_charge(sub, today, first_payment_recorded=False):
    if sub.status != "active":
        return None
    first_due = first_charge_date(sub)
    if today < first_due and not (sub.one_cycle and first_payment_recorded):
        return first_due
    if sub.one_cycle:
        return None
    interval = billing_interval_days(sub)
    return first_due + timedelta(days=interval * ((today - first_due).days // interval + 1))
