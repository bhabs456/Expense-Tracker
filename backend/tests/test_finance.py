from datetime import date, timedelta
from decimal import Decimal
from concurrent.futures import ThreadPoolExecutor
import pytest

from app.finance import add_months

P = "/api/v1"


def ok(r, status=200):
    assert r.status_code == status, r.text
    return r.json()


def exp(amount="100.00", day="2026-11-10", **kw):
    return dict(
        amount=amount,
        date=day,
        category="Food & Drinks",
        subcategory="Street Food, Snacks & Beverages",
        payment_method="UPI",
        notes="Lunch",
        **kw,
    )


def batch(c, *items, **kw):
    return c.post(P + "/expenses/batch", json={"items": list(items), **kw})


def stipend(c, month="2026-10-01", amount="1000.00", **kw):
    return c.post(
        P + "/stipends",
        json={
            "earning_month": month,
            "expected_amount": amount,
            "received_amount": amount,
            "received_date": "2026-11-02",
            "confirmed": True,
            **kw,
        },
    )


def dash(c, month="2026-11"):
    return ok(c.get(P + "/dashboard", params={"month": month}))


def tx(c, amount="100.00", type="credit", day="2026-11-05", **kw):
    r = exp(amount, day)
    r.update(
        type=type,
        category="Bonus" if type == "credit" else "Shopping",
        subcategory="" if type == "credit" else "Clothing",
        **kw,
    )
    return c.post(P + "/savings/transactions", json=r)


def sub(c, day="2026-11-15", **kw):
    return c.post(
        P + "/subscriptions",
        json={
            "name": "Music",
            "subcategory": "Streaming",
            "amount": "100.00",
            "start_date": day,
            "payment_method": "UPI",
            "first_payment_made": True,
            **kw,
        },
    )


def test_stipend_earning_month_allocation_and_late_receipt(client):
    ok(stipend(client, received_date="2027-01-02"), 201)
    assert dash(client)["budget"] == 1000
    assert dash(client, "2026-12")["budget"] == 0


def test_pending_budget(client):
    ok(stipend(client, confirmed=False, received_amount=0, received_date=None), 201)
    d = dash(client)
    assert d["budget"] == 0 and d["stipend_pending"]


def test_exact_decimal_and_refund_recalculation(client):
    ok(stipend(client), 201)
    e = ok(batch(client, exp("123.45")), 201)["items"][0]
    ok(
        client.post(
            f"{P}/expenses/{e['id']}/refunds",
            json={"amount": "23.44", "date": "2027-01-02"},
        ),
        201,
    )
    assert Decimal(str(dash(client)["spending"])) == Decimal("100.01")
    s = ok(client.get(P + "/savings/summary"))
    assert Decimal(str(s["accumulated"])) == Decimal("899.99")


def test_refunds_reject_excess_and_invalid_dates(client):
    e = ok(batch(client, exp()), 201)["items"][0]
    ok(
        client.post(
            f"{P}/expenses/{e['id']}/refunds", json={"amount": 60, "date": "2026-11-11"}
        ),
        201,
    )
    for amount, day in [(41, "2026-11-11"), (1, "2026-11-01"), (1, "2028-01-01")]:
        assert (
            client.post(
                f"{P}/expenses/{e['id']}/refunds", json={"amount": amount, "date": day}
            ).status_code
            == 422
        )
    changed = exp("50")
    assert client.patch(f"{P}/expenses/{e['id']}", json=changed).status_code == 422


def test_delete_requires_confirmation_cascades_refunds(client):
    e = ok(batch(client, exp()), 201)["items"][0]
    ok(
        client.post(
            f"{P}/expenses/{e['id']}/refunds", json={"amount": 25, "date": "2026-11-11"}
        ),
        201,
    )
    assert client.delete(f"{P}/expenses/{e['id']}").status_code == 409
    ok(client.delete(f"{P}/expenses/{e['id']}?confirm=true"))
    assert dash(client)["spending"] == 0
    assert not ok(client.get(P + "/expenses"))["items"]


def test_batch_atomic_validation(client):
    assert batch(client, exp(), exp("-1")).status_code == 422
    assert not ok(client.get(P + "/expenses"))["items"]


def test_batch_domain_validation_is_atomic(client):
    bad = exp()
    bad["category"] = "Custom"
    assert batch(client, exp(), bad).status_code == 422
    assert not ok(client.get(P + "/expenses"))["items"]


def test_duplicate_warning_and_override(client):
    assert batch(client, exp(), exp()).status_code == 409
    assert not ok(client.get(P + "/expenses"))["items"]
    ok(batch(client, exp(), exp(), confirm_duplicates=True), 201)
    assert ok(client.get(P + "/expenses"))["total"] == 2


def test_savings_separation_and_negative_confirmation(client):
    assert batch(client, exp(savings_funded=True)).status_code == 409
    assert not ok(client.get(P + "/savings/transactions"))["items"]
    ok(batch(client, exp(savings_funded=True), confirm_negative_savings=True), 201)
    assert dash(client)["spending"] == 0
    assert not ok(client.get(P + "/calendar?month=2026-11"))["items"]
    assert ok(client.get(P + "/savings/summary"))["accumulated"] == -100
    assert ok(client.get(P + "/analytics?month=2026-11"))["selected"]["spending"] == 0


def test_backdated_running_balances_include_only_available_completed_months(client):
    ok(stipend(client), 201)
    ok(tx(client, "50", day="2026-11-10"), 201)
    ok(tx(client, "200", type="debit", day="2026-12-02"), 201)
    rows = ok(client.get(P + "/savings/transactions"))["items"]
    assert rows[0]["running_balance"] == 850 and rows[1]["running_balance"] == 50
    e = ok(batch(client, exp("100")), 201)["items"][0]
    rows = ok(client.get(P + "/savings/transactions"))["items"]
    assert rows[0]["running_balance"] == 750
    ok(client.patch(f"{P}/expenses/{e['id']}", json=exp("150")))
    assert (
        ok(client.get(P + "/savings/transactions"))["items"][0]["running_balance"]
        == 700
    )


def test_current_month_projection_excluded(client, clock):
    clock[0] = date(2026, 11, 20)
    ok(stipend(client), 201)
    ok(batch(client, exp()), 201)
    s = ok(client.get(P + "/savings/summary"))
    assert s["accumulated"] == 0 and s["projected"] == 900
    clock[0] = date(2026, 12, 1)
    assert ok(client.get(P + "/savings/summary"))["accumulated"] == 900


def test_savings_credit_edit_delete_recompute(client):
    a = ok(tx(client, "100"), 201)
    ok(tx(client, "50", type="debit", day="2026-11-06"), 201)
    edited = exp("25", "2026-11-05")
    edited.update(type="credit", category="Bonus", subcategory="")
    assert (
        client.patch(f"{P}/savings/transactions/{a['id']}", json=edited).status_code
        == 409
    )
    edited["confirm_negative_savings"] = True
    ok(client.patch(f"{P}/savings/transactions/{a['id']}", json=edited))
    assert ok(client.get(P + "/savings/summary"))["accumulated"] == -25
    assert (
        client.delete(f"{P}/savings/transactions/{a['id']}?confirm=true").status_code
        == 409
    )
    ok(
        client.delete(
            f"{P}/savings/transactions/{a['id']}?confirm=true&confirm_negative_savings=true"
        )
    )
    assert ok(client.get(P + "/savings/summary"))["accumulated"] == -50


def test_savings_search_filters_pagination(client):
    ok(tx(client, "100"), 201)
    ok(tx(client, "20", type="debit", day="2026-11-06"), 201)
    r = ok(
        client.get(
            P
            + "/savings/transactions?search=Lunch&type=credit&category=Bonus&payment_method=UPI&start=2026-11-01&end=2026-11-05"
        )
    )
    assert r["total"] == 1 and r["items"][0]["running_balance"] == 100


def test_future_and_prestart_transactions_rejected(client):
    assert batch(client, exp(day="2026-10-31")).status_code == 422
    assert batch(client, exp(day="2028-01-01")).status_code == 422
    assert tx(client, day="2026-10-31").status_code == 422


def test_monthly_billing_no_duplicates_tombstones(client, clock):
    clock[0] = date(2027, 1, 31)
    s = ok(sub(client, "2027-01-31"), 201)
    clock[0] = date(2027, 4, 1)
    ok(client.post(P + "/subscriptions/process"))
    rows = ok(client.get(P + "/expenses"))["items"]
    assert {r["date"] for r in rows} == {"2027-01-31", "2027-02-28", "2027-03-31"}
    feb = next(r for r in rows if r["date"] == "2027-02-28")
    ok(client.delete(f"{P}/expenses/{feb['id']}?confirm=true"))
    ok(client.post(P + "/subscriptions/process"))
    ok(client.post(P + "/subscriptions/process"))
    assert ok(client.get(P + "/expenses"))["total"] == 2


def test_pause_resume_skips_paused_months(client, clock):
    clock[0] = date(2026, 11, 15)
    s = ok(sub(client), 201)
    ok(client.post(f"{P}/subscriptions/{s['id']}/pause"))
    clock[0] = date(2027, 1, 20)
    ok(client.post(f"{P}/subscriptions/{s['id']}/resume"))
    clock[0] = date(2027, 2, 15)
    ok(client.post(P + "/subscriptions/process"))
    assert {r["date"] for r in ok(client.get(P + "/expenses"))["items"]} == {
        "2026-11-15",
        "2027-02-15",
    }


def test_subscription_change_only_future_and_delete_preserves_expenses(client, clock):
    clock[0] = date(2026, 11, 15)
    s = ok(sub(client), 201)
    clock[0] = date(2026, 12, 16)
    ok(
        client.patch(
            f"{P}/subscriptions/{s['id']}",
            json={
                "name": "Music",
                "amount": 200,
                "category": "Subscriptions",
                "subcategory": "Streaming",
                "payment_method": "UPI",
            },
        )
    )
    clock[0] = date(2027, 1, 15)
    ok(client.post(P + "/subscriptions/process"))
    rows = ok(client.get(P + "/expenses"))["items"]
    assert [r["amount"] for r in rows] == [200, 100, 100]
    ok(client.delete(f"{P}/subscriptions/{s['id']}?confirm=true"))
    assert ok(client.get(P + "/expenses"))["total"] == 3
    assert all(
        r["subscription_id"] is None for r in ok(client.get(P + "/expenses"))["items"]
    )


def test_first_payment_match_is_explicit(client, clock):
    clock[0] = date(2026, 11, 15)
    r = exp("100", "2026-11-15")
    r.update(category="Subscriptions", subcategory="Streaming")
    e = ok(batch(client, r), 201)["items"][0]
    response = sub(client)
    assert (
        response.status_code == 409
        and response.json()["detail"]["code"] == "initial_payment_match"
    )
    assert not ok(client.get(P + "/subscriptions"))
    ok(sub(client, existing_expense_id=e["id"]), 201)
    assert ok(client.get(P + "/expenses"))["total"] == 1


def test_cancel_stops_future_billing(client, clock):
    clock[0] = date(2026, 11, 15)
    s = ok(sub(client), 201)
    ok(client.post(f"{P}/subscriptions/{s['id']}/cancel"))
    clock[0] = date(2027, 3, 15)
    ok(client.post(P + "/subscriptions/process"))
    assert ok(client.get(P + "/expenses"))["total"] == 1


def test_tracking_start_excludes_subscription_prior_period(client):
    assert sub(client, "2026-10-15").status_code == 422


def test_backup_roundtrip_safety_and_sequences(client):
    ok(stipend(client), 201)
    ok(batch(client, exp("123.45")), 201)
    ok(tx(client, "50.01"), 201)
    backup = ok(client.post(P + "/backups"))
    assert backup["tables"]["expenses"][0]["amount"] == "123.45"
    ok(batch(client, exp("99", "2026-11-11")), 201)
    assert (
        client.post(
            P + "/backups/restore", json={"confirmation": "no", "backup": backup}
        ).status_code
        == 422
    )
    r = ok(
        client.post(
            P + "/backups/restore", json={"confirmation": "RESTORE", "backup": backup}
        )
    )
    safety = ok(client.get(P + "/backups/" + r["safety_backup"]))
    assert len(safety["tables"]["expenses"]) == 2
    assert ok(client.get(P + "/expenses"))["total"] == 1
    e = ok(batch(client, exp("7", "2026-11-12")), 201)["items"][0]
    assert e["id"] > 1
    assert ok(client.get(P + "/savings/summary"))["accumulated"] == 919.56


def test_malformed_backup_preserves_live_data(client):
    ok(batch(client, exp()), 201)
    backup = ok(client.post(P + "/backups"))
    backup["tables"]["expenses"][0]["amount"] = "-5.00"
    assert (
        client.post(
            P + "/backups/restore", json={"confirmation": "RESTORE", "backup": backup}
        ).status_code
        == 422
    )
    assert dash(client)["spending"] == 100
    backup = ok(client.post(P + "/backups"))
    backup["tables"].pop("stipends")
    assert (
        client.post(
            P + "/backups/restore", json={"confirmation": "RESTORE", "backup": backup}
        ).status_code
        == 422
    )
    assert dash(client)["spending"] == 100


def test_safety_backup_failure_preserves_live_data(client, monkeypatch):
    ok(batch(client, exp()), 201)
    backup = ok(client.post(P + "/backups"))
    from app import backups

    monkeypatch.setattr(
        backups, "save", lambda *args: (_ for _ in ()).throw(OSError("Disk full"))
    )
    with pytest.raises(OSError):
        client.post(
            P + "/backups/restore", json={"confirmation": "RESTORE", "backup": backup}
        )
    assert dash(client)["spending"] == 100


def test_settings_validation(client):
    assert (
        client.patch(
            P + "/settings",
            json={
                "minimum_savings_percent": 60,
                "stretch_savings_percent": 40,
                "default_payment_method": "UPI",
                "theme": "dark",
            },
        ).status_code
        == 422
    )
    s = ok(
        client.patch(
            P + "/settings",
            json={
                "minimum_savings_percent": 30,
                "stretch_savings_percent": 60,
                "default_payment_method": "Cash",
                "theme": "dark",
            },
        )
    )
    assert s["theme"] == "dark"


def test_pagination_regular_history(client):
    ok(batch(client, *[exp(str(i + 1)) for i in range(21)]), 201)
    assert len(ok(client.get(P + "/expenses"))["items"]) == 20
    assert len(ok(client.get(P + "/expenses?page=2"))["items"]) == 1


def test_origin_and_host_protection(client):
    assert (
        client.post(
            P + "/backups", headers={"origin": "https://attacker.example"}
        ).status_code
        == 403
    )
    assert (
        client.get(P + "/settings", headers={"host": "attacker.example"}).status_code
        == 400
    )


def test_backup_retains_deleted_subscription_occurrences(client, clock):
    clock[0] = date(2026, 11, 15)
    ok(sub(client), 201)
    e = ok(client.get(P + "/expenses"))["items"][0]
    ok(client.delete(f"{P}/expenses/{e['id']}?confirm=true"))
    backup = ok(client.post(P + "/backups"))
    assert backup["tables"]["subscription_occurrences"][0]["state"] == "deleted"
    ok(
        client.post(
            P + "/backups/restore", json={"confirmation": "RESTORE", "backup": backup}
        )
    )
    ok(client.post(P + "/subscriptions/process"))
    assert ok(client.get(P + "/expenses"))["total"] == 0


def test_concurrent_catchup_generates_one_occurrence(client, clock):
    clock[0] = date(2026, 11, 15)
    ok(sub(client), 201)
    clock[0] = date(2026, 12, 15)
    with ThreadPoolExecutor(max_workers=4) as executor:
        responses = list(
            executor.map(lambda _: client.post(P + "/subscriptions/process"), range(4))
        )
    assert all(r.status_code == 200 for r in responses)
    assert sum(r.json()["generated"] for r in responses) == 1
    assert ok(client.get(P + "/expenses"))["total"] == 2


def test_regular_overspending_allowed_and_warning_thresholds(client):
    ok(stipend(client), 201)
    ok(batch(client, exp("800")), 201)
    assert dash(client)["usage_percent"] == 80
    ok(batch(client, exp("300", "2026-11-11")), 201)
    assert dash(client)["remaining"] == -100


def test_monthly_renewal_crosses_leap_february(client, clock):
    clock[0] = date(2028, 1, 31)
    ok(sub(client, "2028-01-31"), 201)
    clock[0] = date(2028, 3, 1)
    ok(client.post(P + "/subscriptions/process"))
    assert {r["date"] for r in ok(client.get(P + "/expenses"))["items"]} == {
        "2028-01-31",
        "2028-02-29",
    }


def test_subscription_charge_edit_does_not_change_renewals(client, clock):
    clock[0] = date(2026, 11, 15)
    ok(sub(client), 201)
    e = ok(client.get(P + "/expenses"))["items"][0]
    edited = exp("150", "2026-11-15")
    edited.update(category="Subscriptions", subcategory="Streaming")
    ok(client.patch(f"{P}/expenses/{e['id']}", json=edited))
    clock[0] = date(2026, 12, 15)
    ok(client.post(P + "/subscriptions/process"))
    assert [r["amount"] for r in ok(client.get(P + "/expenses"))["items"]] == [100, 150]


def test_unpaid_first_payment_and_tracking_date_anchor(client, clock):
    clock[0] = date(2026, 11, 10)
    result = client.post(
        P + "/subscriptions",
        json={
            "name": "Plan",
            "amount": "150",
            "start_date": "2026-11-01",
            "subcategory": "Streaming",
            "payment_method": "UPI",
            "first_payment_made": False,
        },
    )
    ok(result, 201)
    listed = ok(client.get(P + "/subscriptions"))[0]
    assert listed["next_charge"] == "2026-12-01"
    assert listed["first_payment_status"] == "not_recorded"
    assert ok(client.get(P + "/expenses"))["total"] == 0
    clock[0] = date(2026, 11, 30)
    ok(client.post(P + "/subscriptions/process"))
    assert ok(client.get(P + "/expenses"))["total"] == 0
    clock[0] = date(2026, 12, 1)
    ok(client.post(P + "/subscriptions/process"))
    assert [e["date"] for e in ok(client.get(P + "/expenses"))["items"]] == [
        "2026-12-01"
    ]


def test_calendar_renewals_preserve_legacy_processed_history(client, clock):
    clock[0] = date(2026, 11, 15)
    subscription = ok(sub(client), 201)
    backup = ok(client.post(P + "/backups"))
    expense = backup["tables"]["expenses"][0].copy()
    expense.update(id=2, date="2027-01-31")
    backup["tables"]["expenses"].append(expense)
    backup["tables"]["subscription_occurrences"].append(
        {
            "id": 2,
            "subscription_id": subscription["id"],
            "billing_date": "2027-01-31",
            "state": "generated",
            "expense_id": 2,
        }
    )
    clock[0] = date(2027, 1, 31)
    ok(
        client.post(
            P + "/backups/restore", json={"confirmation": "RESTORE", "backup": backup}
        )
    )
    ok(client.post(P + "/subscriptions/process"))
    assert {e["date"] for e in ok(client.get(P + "/expenses"))["items"]} == {
        "2026-11-15",
        "2027-01-31",
    }
    clock[0] = date(2027, 2, 15)
    ok(client.post(P + "/subscriptions/process"))
    assert ok(client.get(P + "/expenses"))["total"] == 3
    assert ok(client.get(P + "/subscriptions"))[0]["next_charge"] == "2027-03-15"


def test_v11_catalog_and_strict_pair_validation(client):
    categories = ok(client.get(P + "/catalog"))["categories"]
    subcategories = [sub for options in categories.values() for sub in options]
    assert len(categories) == 11
    assert len(subcategories) == len(set(subcategories)) == 42
    metro = {**exp("45"), "category": "Transport", "subcategory": "Metro"}
    ok(batch(client, metro), 201)
    assert batch(client, {**metro, "subcategory": "Groceries"}).status_code == 422
    assert batch(client, {**metro, "subcategory": ""}).status_code == 422
    assert ok(client.get(P + "/expenses?category=Transport&subcategory=Metro"))["total"] == 1
    assert ok(client.get(P + "/expenses?category=Transport&subcategory=Fuel"))["total"] == 0


def test_month_end_saves_entire_leftover_once_without_deducting_goal(client, clock):
    clock[0] = date(2026, 11, 30)
    ok(stipend(client, amount="20000"), 201)
    ok(client.patch(P + "/settings", json={
        "minimum_savings_percent": 50,
        "stretch_savings_percent": 60,
        "default_payment_method": "UPI",
        "theme": "dark",
    }))
    ok(batch(client, exp("8000")), 201)
    d = dash(client)
    assert d["budget"] == 20000 and d["minimum_goal"] == 10000
    assert d["spending"] == 8000 and d["remaining"] == 12000
    summary = ok(client.get(P + "/savings/summary"))
    assert summary["projected"] == 12000 and summary["accumulated"] == 0
    assert summary["current_month"]["savings_available_on"] == "2026-12-01"
    clock[0] = date(2026, 12, 1)
    for _ in range(3):
        summary = ok(client.get(P + "/savings/summary"))
        assert summary["accumulated"] == summary["completed_month_savings"] == 12000
    assert summary["history"][0]["savings"] == 12000
    assert ok(client.get(P + "/savings/transactions"))["total"] == 0
    assert dash(client, "2026-12")["budget"] == 0
    ok(client.patch(P + "/settings", json={
        "minimum_savings_percent": 10,
        "stretch_savings_percent": 20,
        "default_payment_method": "UPI",
        "theme": "dark",
    }))
    assert ok(client.get(P + "/savings/summary"))["accumulated"] == 12000


def test_savings_credits_purchases_and_refunds_stay_outside_monthly_budget(client, clock):
    clock[0] = date(2026, 11, 30)
    ok(stipend(client, amount="20000"), 201)
    ok(stipend(client, month="2026-11-01", amount="40000"), 201)
    expense = ok(batch(client, exp("8000")), 201)["items"][0]
    ok(tx(client, "3000"), 201)
    purchase = ok(tx(client, "1000", type="debit", day="2026-11-20"), 201)
    rows = ok(client.get(P + "/savings/transactions"))["items"]
    assert next(r for r in rows if r["id"] == purchase["id"])["running_balance"] == 2000
    summary = ok(client.get(P + "/savings/summary"))
    assert summary["accumulated"] == 2000 and summary["projected"] == 12000
    assert dash(client)["spending"] == 8000 and dash(client)["budget"] == 20000
    clock[0] = date(2026, 12, 1)
    summary = ok(client.get(P + "/savings/summary"))
    assert summary["completed_month_savings"] == 12000
    assert summary["ledger_credits"] == 3000 and summary["ledger_debits"] == 1000
    assert summary["accumulated"] == 14000
    assert dash(client, "2026-12")["budget"] == 40000
    purchase = ok(tx(client, "500", type="debit", day="2026-12-01"), 201)
    rows = ok(client.get(P + "/savings/transactions"))["items"]
    assert next(r for r in rows if r["id"] == purchase["id"])["running_balance"] == 13500
    assert dash(client, "2026-12")["spending"] == 0
    clock[0] = date(2026, 12, 2)
    ok(client.post(f"{P}/expenses/{expense['id']}/refunds", json={
        "amount": "2000", "date": "2026-12-02",
    }), 201)
    summary = ok(client.get(P + "/savings/summary"))
    assert summary["completed_month_savings"] == 14000
    assert summary["accumulated"] == 15500
    assert dash(client, "2026-12")["budget"] == 40000
    assert dash(client, "2026-12")["spending"] == 0


def test_legacy_food_backup_can_still_be_restored(client):
    ok(batch(client, exp()), 201)
    backup = ok(client.post(P + "/backups"))
    backup["tables"]["expenses"][0]["subcategory"] = "Meals"
    ok(client.post(P + "/backups/restore", json={
        "confirmation": "RESTORE", "backup": backup,
    }))
    restored = ok(client.get(P + "/expenses"))["items"][0]
    assert restored["subcategory"] == "Meals"
    assert restored["amount"] == 100


def test_future_calendar_browsing_does_not_allow_future_expenses(client, clock):
    clock[0] = date(2026, 11, 1)
    calendar = ok(client.get(P + "/calendar", params={"month": "2026-12"}))
    assert calendar == {"items": [], "days": []}
    assert batch(client, exp(day="2026-12-01")).status_code == 422
    assert client.get(P + "/calendar", params={"month": "2026-10"}).status_code == 422


def test_explicit_upcoming_payment_uses_due_date_then_same_day_monthly(client, clock):
    clock[0] = date(2026, 11, 1)
    response = client.post(P + "/subscriptions", json={
        "name": "YT Premium", "subcategory": "Streaming", "amount": "149", "start_date": "2026-11-01",
        "first_billing_date": "2026-11-22", "payment_method": "UPI",
        "first_payment_made": False,
    })
    ok(response, 201)
    listed = ok(client.get(P + "/subscriptions"))[0]
    assert listed["next_charge"] == listed["first_payment_date"] == "2026-11-22"
    assert listed["first_payment_status"] == "scheduled"
    assert ok(client.get(P + "/expenses"))["total"] == 0
    for day, next_day, count in [
        (date(2026, 11, 22), "2026-12-22", 1),
        (date(2026, 12, 22), "2027-01-22", 2),
        (date(2027, 1, 22), "2027-02-22", 3),
    ]:
        clock[0] = day
        for _ in range(2):
            ok(client.post(P + "/subscriptions/process"))
        assert ok(client.get(P + "/expenses"))["total"] == count
        assert ok(client.get(P + "/subscriptions"))[0]["next_charge"] == next_day
    assert {r["date"] for r in ok(client.get(P + "/expenses"))["items"]} == {
        "2026-11-22", "2026-12-22", "2027-01-22",
    }


def test_already_paid_uses_actual_payment_and_editable_next_date(client, clock):
    clock[0] = date(2026, 11, 10)
    ok(client.post(P + "/subscriptions", json={
        "name": "Existing plan", "subcategory": "Streaming", "amount": "199", "start_date": "2026-11-05",
        "first_billing_date": "2026-11-22", "payment_method": "UPI",
        "first_payment_made": True,
    }), 201)
    rows = ok(client.get(P + "/expenses"))["items"]
    assert len(rows) == 1 and rows[0]["date"] == "2026-11-05"
    subscription = ok(client.get(P + "/subscriptions"))[0]
    assert subscription["first_payment_status"] == "paid"
    assert subscription["first_payment_date"] == "2026-11-05"
    assert subscription["next_charge"] == "2026-11-22"
    clock[0] = date(2026, 11, 22)
    assert ok(client.get(P + "/subscriptions"))[0]["next_charge"] == "2026-12-22"
    assert {e["date"] for e in ok(client.get(P + "/expenses"))["items"]} == {
        "2026-11-05", "2026-11-22",
    }


def test_upcoming_payment_due_today_is_recorded_once(client, clock):
    clock[0] = date(2026, 11, 1)
    ok(client.post(P + "/subscriptions", json={
        "name": "Due today", "subcategory": "Streaming", "amount": "49", "start_date": "2026-11-01",
        "first_billing_date": "2026-11-01", "payment_method": "UPI",
    }), 201)
    for _ in range(2):
        listed = ok(client.get(P + "/subscriptions"))[0]
    assert listed["next_charge"] == "2026-12-01"
    assert listed["first_payment_status"] == "paid"
    assert ok(client.get(P + "/expenses"))["total"] == 1


def test_explicit_payment_date_validation(client, clock):
    clock[0] = date(2026, 11, 10)
    base = dict(name="Plan", subcategory="Streaming", amount="100", start_date="2026-11-10",
                first_billing_date="2026-11-22", payment_method="UPI")
    for changes in [
        {"first_billing_date": "2026-11-09"},
        {"start_date": "2026-11-11", "first_payment_made": True},
        {"first_billing_date": "2026-11-10", "first_payment_made": True},
        {"first_billing_date": "2026-10-31"},
    ]:
        assert client.post(P + "/subscriptions", json={**base, **changes}).status_code == 422
    assert ok(client.get(P + "/subscriptions")) == []
    assert ok(client.get(P + "/expenses"))["total"] == 0


def test_first_upcoming_payment_tombstone_is_preserved(client, clock):
    clock[0] = date(2026, 11, 1)
    ok(client.post(P + "/subscriptions", json={
        "name": "Upcoming", "subcategory": "Streaming", "amount": "99", "start_date": "2026-11-01",
        "first_billing_date": "2026-11-22", "payment_method": "UPI",
    }), 201)
    clock[0] = date(2026, 11, 22)
    ok(client.post(P + "/subscriptions/process"))
    expense = ok(client.get(P + "/expenses"))["items"][0]
    ok(client.delete(f"{P}/expenses/{expense['id']}?confirm=true"))
    assert ok(client.get(P + "/subscriptions"))[0]["first_payment_status"] == "deleted"
    ok(client.post(P + "/subscriptions/process"))
    assert ok(client.get(P + "/expenses"))["total"] == 0
    clock[0] = date(2026, 12, 22)
    ok(client.post(P + "/subscriptions/process"))
    assert [e["date"] for e in ok(client.get(P + "/expenses"))["items"]] == ["2026-12-22"]


@pytest.mark.parametrize("version", [3, 4])
def test_legacy_backup_retains_explicit_billing_schedule(client, clock, version):
    clock[0] = date(2026, 11, 1)
    ok(client.post(P + "/subscriptions", json={
        "name": "YT", "subcategory": "Streaming", "amount": "149", "start_date": "2026-11-01",
        "first_billing_date": "2026-11-22", "payment_method": "UPI",
    }), 201)
    backup = ok(client.post(P + "/backups"))
    assert backup["version"] == 7
    backup["version"] = version
    subscription = backup["tables"]["subscriptions"][0]
    subscription.pop("billing_months")
    subscription.pop("next_month_budget")
    if version == 3:
        subscription.pop("one_cycle")
    ok(client.post(P + "/backups/restore", json={"confirmation": "RESTORE", "backup": backup}))
    restored = ok(client.get(P + "/subscriptions"))[0]
    assert restored["next_charge"] == "2026-11-22"
    assert restored["billing_months"] == 1
    assert ok(client.get(P + "/expenses"))["total"] == 0


def test_version_one_backup_preserves_legacy_schedule(client, clock):
    clock[0] = date(2026, 11, 1)
    ok(client.post(P + "/subscriptions", json={
        "name": "Legacy", "subcategory": "Streaming", "amount": "149", "start_date": "2026-11-01",
        "payment_method": "UPI", "first_payment_made": False,
    }), 201)
    backup = ok(client.post(P + "/backups"))
    backup["version"] = 1
    for subscription in backup["tables"]["subscriptions"]:
        subscription.pop("first_billing_date")
        subscription.pop("subcategory")
        subscription.pop("one_cycle")
        subscription.pop("billing_months")
        subscription.pop("next_month_budget")
    ok(client.post(P + "/backups/restore", json={"confirmation": "RESTORE", "backup": backup}))
    listed = ok(client.get(P + "/subscriptions"))[0]
    assert listed["next_charge"] == "2026-12-01"
    assert listed["first_payment_status"] == "not_recorded"
    assert ok(client.get(P + "/expenses"))["total"] == 0


def test_weekly_spending_includes_sunday_and_excludes_savings_across_months(client, clock):
    clock[0] = date(2026, 12, 6)  # Sunday
    ok(stipend(client), 201)
    expenses = ok(
        batch(
            client,
            exp("123.45", "2026-11-30"),
            exp("20.00", "2026-12-05"),
            exp("90.00", "2026-12-06"),
            exp("25.50", "2026-11-01"),
        ),
        201,
    )["items"]
    ok(
        client.post(
            f"{P}/expenses/{expenses[0]['id']}/refunds",
            json={"amount": "23.44", "date": "2026-12-06"},
        ),
        201,
    )
    ok(tx(client, "55.00", type="debit", day="2026-12-05"), 201)
    expected = {"start": "2026-11-30", "end": "2026-12-06", "spending": 210.01}
    december_dashboard = dash(client, "2026-12")
    assert december_dashboard["week"] == expected
    assert december_dashboard["spending"] == 110
    assert dash(client, "2026-11")["week"] == expected

    november = ok(client.get(P + "/analytics?month=2026-11"))
    december = ok(client.get(P + "/analytics?month=2026-12"))
    assert november["weeks"][0] == {
        "start": "2026-10-26",
        "end": "2026-11-01",
        "spending": 25.50,
    }
    assert november["weeks"][-1] == expected
    assert december["weeks"] == [expected]
    assert november["selected"]["spending"] == 125.51
    assert december["selected"]["spending"] == 110

    clock[0] = date(2026, 12, 7)  # Monday
    assert dash(client, "2026-12")["week"] == {
        "start": "2026-12-07",
        "end": "2026-12-13",
        "spending": 0,
    }


def test_automatic_backup_sunday_cutoff_and_catch_up(client):
    from datetime import datetime, timezone

    from app import backups, main

    ok(batch(client, exp("123.45", "2026-11-05")), 201)

    def tick(day, hour, minute):
        with main.financial_session() as db:
            backups.weekly_backup(
                db, datetime(2026, 11, day, hour, minute, tzinfo=timezone.utc)
            )

    tick(8, 11, 29)  # Sunday 16:59 in India
    assert [file["name"] for file in ok(client.get(P + "/backups"))] == [
        "auto-2026-11-01.json"
    ]

    tick(8, 11, 30)  # Sunday 17:00 in India
    name = "auto-2026-11-08.json"
    snapshot = ok(client.get(P + "/backups/" + name))
    assert snapshot["tables"]["expenses"][0]["amount"] == "123.45"
    ok(batch(client, exp("12.34", "2026-11-09")), 201)
    tick(9, 11, 30)
    assert ok(client.get(P + "/backups/" + name)) == snapshot

    tick(30, 11, 30)  # Catch up after three missed Sundays
    assert [file["name"] for file in ok(client.get(P + "/backups"))] == [
        "auto-2026-11-29.json",
        "auto-2026-11-08.json",
        "auto-2026-11-01.json",
    ]
    ok(
        client.post(
            P + "/backups/restore", json={"confirmation": "RESTORE", "backup": snapshot}
        )
    )
    assert ok(client.get(P + "/expenses"))["total"] == 1


def test_automatic_backup_retries_after_failed_publish(client, monkeypatch):
    from datetime import datetime, timezone

    from app import backups, main

    now = datetime(2026, 11, 8, 11, 30, tzinfo=timezone.utc)

    def fail_publish(*_):
        raise OSError("Disk full")

    with monkeypatch.context() as patch:
        patch.setattr(backups.os, "replace", fail_publish)
        with pytest.raises(OSError, match="Disk full"), main.financial_session() as db:
            backups.weekly_backup(db, now)

    assert list(backups.DIRECTORY.iterdir()) == []
    with main.financial_session() as db:
        backups.weekly_backup(db, now)
    assert ok(client.get(P + "/backups"))[0]["name"] == "auto-2026-11-08.json"


def test_one_cycle_paid_then_extended_and_limited_again(client, clock):
    clock[0] = date(2026, 11, 8)
    subscription = ok(sub(client, "2026-11-08", one_cycle=True), 201)
    url = f"{P}/subscriptions/{subscription['id']}"
    details = {
        field: subscription[field]
        for field in ("name", "amount", "category", "subcategory", "payment_method")
    }
    assert ok(client.get(P + "/subscriptions"))[0]["next_charge"] is None

    clock[0] = date(2027, 1, 8)
    ok(client.patch(url, json=details))
    assert ok(client.get(P + "/subscriptions"))[0]["one_cycle"] is True
    ok(client.patch(url, json={**details, "one_cycle": False}))
    assert ok(client.get(P + "/subscriptions"))[0]["next_charge"] == "2027-02-08"
    assert ok(client.get(P + "/expenses"))["total"] == 1

    clock[0] = date(2027, 2, 8)
    assert ok(client.post(P + "/subscriptions/process"))["generated"] == 1

    clock[0] = date(2027, 3, 8)  # The next renewal would be due today.
    ok(client.patch(url, json={**details, "one_cycle": True}))
    assert ok(client.get(P + "/subscriptions"))[0]["next_charge"] is None
    assert {e["date"] for e in ok(client.get(P + "/expenses"))["items"]} == {
        "2026-11-08", "2027-02-08",
    }


@pytest.mark.parametrize("cancel_before_charge", [False, True])
def test_one_cycle_scheduled_first_payment_survives_backup(client, clock, cancel_before_charge):
    clock[0] = date(2026, 11, 8)
    subscription = ok(client.post(P + "/subscriptions", json={
        "name": "One month", "subcategory": "Streaming", "amount": "149",
        "start_date": "2026-11-08", "first_billing_date": "2026-11-22",
        "payment_method": "UPI", "one_cycle": True,
    }), 201)
    assert ok(client.get(P + "/subscriptions"))[0]["next_charge"] == "2026-11-22"
    if cancel_before_charge:
        ok(client.post(f"{P}/subscriptions/{subscription['id']}/cancel"))

    backup = ok(client.post(P + "/backups"))
    ok(client.post(P + "/backups/restore", json={"confirmation": "RESTORE", "backup": backup}))
    clock[0] = date(2027, 2, 22)
    for _ in range(2):
        ok(client.post(P + "/subscriptions/process"))
    listed = ok(client.get(P + "/subscriptions"))[0]
    assert listed["one_cycle"] is True
    assert listed["next_charge"] is None
    expenses = ok(client.get(P + "/expenses"))["items"]
    assert [e["date"] for e in expenses] == ([] if cancel_before_charge else ["2026-11-22"])


@pytest.mark.parametrize("billing_months", [3, 6, 9, 12])
@pytest.mark.parametrize("one_cycle", [False, True])
def test_long_billing_cycles_track_paid_and_renewal_dates(
    client, clock, billing_months, one_cycle
):
    paid = date(2026, 11, 8)
    due = add_months(paid, billing_months)
    clock[0] = paid
    ok(sub(client, paid.isoformat(), billing_months=billing_months, one_cycle=one_cycle), 201)
    plan = ok(client.get(P + "/subscriptions"))[0]
    assert plan["next_charge"] == (None if one_cycle else due.isoformat())

    clock[0] = due - timedelta(days=1)
    assert ok(client.post(P + "/subscriptions/process"))["generated"] == 0
    clock[0] = due
    assert ok(client.post(P + "/subscriptions/process"))["generated"] == int(not one_cycle)
    assert ok(client.post(P + "/subscriptions/process"))["generated"] == 0
    assert ok(client.get(P + "/expenses"))["total"] == (1 if one_cycle else 2)
    assert ok(client.get(P + "/subscriptions"))[0]["next_charge"] == (
        None if one_cycle else add_months(due, billing_months).isoformat()
    )


def test_scheduled_six_month_plan_keeps_interval_when_one_cycle_is_lifted(client, clock):
    clock[0] = date(2026, 11, 8)
    due = date(2026, 11, 22)
    plan = ok(
        client.post(P + "/subscriptions", json={
            "name": "Six-month plan",
            "subcategory": "Streaming",
            "amount": "199.99",
            "payment_method": "UPI",
            "start_date": clock[0].isoformat(),
            "first_billing_date": due.isoformat(),
            "billing_months": 6,
            "one_cycle": True,
        }),
        201,
    )
    assert ok(client.get(P + "/subscriptions"))[0]["next_charge"] == due.isoformat()
    clock[0] = due + timedelta(days=181)
    backup = ok(client.post(P + "/backups"))
    ok(client.post(P + "/backups/restore", json={"confirmation": "RESTORE", "backup": backup}))
    details = {
        field: plan[field]
        for field in ("name", "amount", "category", "subcategory", "payment_method")
    }
    ok(client.patch(f"{P}/subscriptions/{plan['id']}", json={**details, "one_cycle": False}))
    restored = ok(client.get(P + "/subscriptions"))[0]
    assert restored["billing_months"] == 6
    assert restored["next_charge"] == "2027-11-22"
    assert [e["date"] for e in ok(client.get(P + "/expenses"))["items"]] == [due.isoformat()]


def test_subscription_rejects_unsupported_billing_interval(client):
    assert sub(client, billing_months=2).status_code == 422


@pytest.mark.parametrize("saved_name", ["Taxi & Auto", "Taxi / Auto", "Cab & Auto"])
def test_cab_subcategory_accepts_old_and_current_backups(client, saved_name):
    transport = ok(client.get(P + "/catalog"))["categories"]["Transport"]
    assert "Cab & Auto" in transport
    assert "Taxi & Auto" not in transport

    expense = {**exp("123.45"), "category": "Transport", "subcategory": "Cab & Auto"}
    created = ok(batch(client, expense), 201)["items"][0]
    backup = ok(client.post(P + "/backups"))
    backup["tables"]["expenses"][0]["subcategory"] = saved_name
    ok(
        client.post(
            P + "/backups/restore", json={"confirmation": "RESTORE", "backup": backup}
        )
    )
    items = ok(
        client.get(P + "/expenses", params={"category": "Transport", "subcategory": "Cab & Auto"})
    )["items"]
    assert len(items) == 1
    assert items[0]["id"] == created["id"]
    assert items[0]["amount"] == created["amount"]
