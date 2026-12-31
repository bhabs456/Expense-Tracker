from calendar import monthrange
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


def add_months(d, n, day=None):
    """The same day n months later, or that month's last day when it is shorter."""
    target = shift(d, n)
    last = monthrange(target.year, target.month)[1]
    return target.replace(day=min(day or d.day, last))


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


def next_budget_window(stipend):
    """Days when the stipend for next month's budget has already arrived."""
    if not stipend.confirmed or not stipend.received_date:
        return None
    start = max(stipend.received_date, stipend.earning_month)
    end = shift(stipend.earning_month) - timedelta(days=1)
    return (start, end) if start <= end else None


def next_budget_windows(db):
    stipends = db.scalars(select(Stipend).order_by(Stipend.earning_month))
    return [w for s in stipends if (w := next_budget_window(s))]


def can_use_next_budget(db, day):
    return any(start <= day <= end for start, end in next_budget_windows(db))


def budget_month(row):
    return shift(row["date"]) if row["next_month_budget"] else month(row["date"])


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
        values = record(e)
        rows.append(
            {
                **values,
                "budget_month": budget_month(values).isoformat()[:7],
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
    selected = [r for r in rows if budget_month(r) == m and r["date"] >= START]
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


def first_charge_date(sub):
    return sub.first_billing_date or add_months(sub.start_date, sub.billing_months)


def charge_dates(sub):
    """Calendar renewals beginning on the first scheduled charge."""
    first = first_charge_date(sub)
    # A plan paid on the 31st returns to the 31st after a shorter month.
    follows_start = first == add_months(sub.start_date, sub.billing_months)
    day = sub.start_date.day if follows_start else first.day
    cycle = 0
    while True:
        yield add_months(first, cycle * sub.billing_months, day)
        cycle += 1


def renewal_dates(sub, through):
    for due in charge_dates(sub):
        if due > through:
            return
        if due >= START:
            yield due


def already_covered(sub, due, last_processed):
    """True for a date that an earlier charge already pays for.

    Older charges followed 30-day cycles, so the calendar date can fall a few
    days after one of them. The first scheduled charge is always the user's date.
    """
    if last_processed is None:
        return False
    if due <= last_processed:
        return True
    half_cycle = timedelta(days=15 * sub.billing_months)
    return due != first_charge_date(sub) and due - last_processed < half_cycle


def legacy_first_charge(sub_row, processed):
    """Move an uncharged default "+30 days" renewal to its calendar date."""
    start, first = sub_row["start_date"], sub_row["first_billing_date"]
    cycle = sub_row["billing_months"]
    if (
        not sub_row["one_cycle"]
        and first == start + timedelta(days=30 * cycle)
        and processed == {start}
    ):
        return add_months(start, cycle)
    return first


def process_subscriptions(db, today):
    count = 0
    for sub in db.scalars(select(Subscription)):
        existing = {
            o.billing_date: o.state
            for o in db.scalars(
                select(Occurrence).where(Occurrence.subscription_id == sub.id)
            )
        }
        # Never add a charge to a period that has already been processed.
        first_due = first_charge_date(sub)
        last_processed = max(existing, default=None)
        initial_paid = (
            sub.start_date < first_due
            and existing.get(sub.start_date) in ("generated", "deleted")
        )
        for d in renewal_dates(sub, today):
            if already_covered(sub, d, last_processed):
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
                    next_month_budget=sub.next_month_budget
                    and can_use_next_budget(db, d),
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


def apply_budget_to_renewals(db, stipend):
    """Move charges recorded before their day's stipend was confirmed."""
    window = next_budget_window(stipend)
    if not window:
        return
    charges = select(Expense).join(Occurrence, Occurrence.expense_id == Expense.id).join(
        Subscription, Subscription.id == Occurrence.subscription_id
    )
    for expense in db.scalars(
        charges.where(
            Subscription.next_month_budget.is_(True), Expense.date.between(*window)
        )
    ):
        expense.next_month_budget = True


def upcoming_charge(sub, today, first_payment_recorded=False, last_processed=None):
    """The next charge the plan itself allows, ignoring pause and cancel."""
    first_due = first_charge_date(sub)
    if sub.one_cycle:
        return first_due if today < first_due and not first_payment_recorded else None
    return next(
        d
        for d in charge_dates(sub)
        if d > today and not already_covered(sub, d, last_processed)
    )
