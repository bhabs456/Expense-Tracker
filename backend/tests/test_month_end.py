from datetime import date, timedelta
from importlib import import_module

import pytest
import sqlalchemy as sa
from alembic.migration import MigrationContext
from alembic.operations import Operations

from test_finance import P, batch, dash, exp, ok, stipend, sub, tx


def december_stipend(c, received="2026-12-31", **kw):
    return stipend(c, "2026-12-01", "25000", received_date=received, **kw)


def restore(c, backup):
    return c.post(
        P + "/backups/restore", json={"confirmation": "RESTORE", "backup": backup}
    )


def listed(c, name=None):
    rows = ok(c.get(P + "/subscriptions"))
    return next(r for r in rows if name is None or r["name"] == name)


def charges(c):
    return sorted(e["date"] for e in ok(c.get(P + "/expenses"))["items"])


@pytest.fixture
def new_year_eve(client, clock):
    clock[0] = date(2026, 12, 31)
    ok(stipend(client, "2026-11-01", "20000", received_date="2026-11-30"), 201)
    ok(december_stipend(client), 201)
    return client


def test_month_end_purchase_can_use_next_months_budget(new_year_eve, clock):
    c = new_year_eve
    saved = ok(
        batch(
            c,
            exp("300", "2026-12-31"),
            exp("2000", "2026-12-31", next_month_budget=True),
        ),
        201,
    )["items"]
    assert [r["next_month_budget"] for r in saved] == [False, True]

    december = dash(c, "2026-12")
    assert december["spending"] == 300 and december["remaining"] == 19700
    assert december["paid_from_next_budget"] == 2000
    assert december["today_spending"] == 2300
    assert december["week"]["spending"] == 2300
    assert {r["budget_month"] for r in december["recent"]} == {"2026-12", "2027-01"}
    day = ok(c.get(P + "/calendar?month=2026-12"))["days"]
    assert day == [{"date": "2026-12-31", "total": 2300}]

    clock[0] = date(2027, 1, 1)
    january = dash(c, "2027-01")
    assert january["budget"] == 25000 and january["spending"] == 2000
    assert [r["date"] for r in january["recent"]] == ["2026-12-31"]
    summary = ok(c.get(P + "/savings/summary"))
    assert [h["savings"] for h in summary["history"]] == [0, 19700]
    assert summary["accumulated"] == 19700

    # A refund returns the money to the month that paid.
    ok(
        c.post(
            f"{P}/expenses/{saved[1]['id']}/refunds",
            json={"amount": "500", "date": "2027-01-01"},
        ),
        201,
    )
    assert dash(c, "2027-01")["spending"] == 1500
    assert dash(c, "2026-12")["spending"] == 300


def test_choice_covers_the_weekend_after_an_early_stipend(client, clock):
    clock[0] = date(2027, 2, 1)  # Entered later, for Sunday 31 January.
    ok(stipend(client, "2027-01-01", "25000", received_date="2027-01-29"), 201)
    assert ok(client.get(P + "/catalog"))["next_budget_windows"] == [
        {"start": "2027-01-29", "end": "2027-01-31"}
    ]
    for day in ("2027-01-29", "2027-01-31"):
        ok(batch(client, exp("10", day, next_month_budget=True)), 201)
    for day in ("2027-01-28", "2027-02-01"):
        assert batch(client, exp("10", day, next_month_budget=True)).status_code == 422
    assert dash(client, "2027-02")["spending"] == 20


def test_choice_needs_a_confirmed_stipend_received_that_month(client, clock):
    clock[0] = date(2027, 1, 4)
    choice = exp("10", "2026-12-31", next_month_budget=True)
    assert batch(client, choice).status_code == 422
    s = ok(december_stipend(client, confirmed=False), 201)
    assert batch(client, choice).status_code == 422
    late = {k: s[k] for k in ("earning_month", "expected_amount", "received_amount")}
    ok(
        client.patch(
            f"{P}/stipends/{s['id']}",
            json={**late, "received_date": "2027-01-04", "confirmed": True},
        )
    )
    assert ok(client.get(P + "/catalog"))["next_budget_windows"] == []
    assert batch(client, choice).status_code == 422


def test_choice_is_rejected_for_savings(new_year_eve):
    row = exp("10", "2026-12-31", next_month_budget=True)
    assert batch(new_year_eve, {**row, "savings_funded": True}).status_code == 422
    for kind in ("credit", "debit"):
        response = tx(
            new_year_eve, "10", kind, "2026-12-31", next_month_budget=True
        )
        assert response.status_code == 422
    ok(tx(new_year_eve, "10", "credit", "2026-12-31"), 201)
    ok(batch(new_year_eve, exp("5", "2026-12-31", savings_funded=True)), 201)


def test_choice_can_be_edited_and_must_follow_the_date(new_year_eve):
    c = new_year_eve
    e = ok(batch(c, exp("10", "2026-12-31")), 201)["items"][0]
    url = f"{P}/expenses/{e['id']}"
    ok(c.patch(url, json=exp("10", "2026-12-31", next_month_budget=True)))
    assert dash(c, "2026-12")["spending"] == 0
    moved = exp("10", "2026-12-30", next_month_budget=True)
    assert c.patch(url, json=moved).status_code == 422
    # Other details stay editable after the stipend is removed.
    for s in ok(c.get(P + "/stipends")):
        ok(c.delete(f"{P}/stipends/{s['id']}?confirm=true"))
    ok(c.patch(url, json=exp("12", "2026-12-31", next_month_budget=True)))
    ok(c.patch(url, json=exp("12", "2026-12-31")))
    assert dash(c, "2026-12")["spending"] == 12


def test_subscription_paid_from_next_budget_charges_each_month_once(
    new_year_eve, clock
):
    c = new_year_eve
    ok(sub(c, "2026-12-31", next_month_budget=True), 201)
    assert dash(c, "2026-12")["spending"] == 0
    assert listed(c)["next_charge"] == "2027-01-31"

    # The renewal runs at midnight, before that day's stipend is confirmed.
    clock[0] = date(2027, 1, 31)
    ok(c.post(P + "/subscriptions/process"))
    assert dash(c, "2027-01")["spending"] == 200
    pending = stipend(c, "2027-01-01", "25000", received_date=None,
                      received_amount="0", confirmed=False)
    s = ok(pending, 201)
    assert dash(c, "2027-01")["spending"] == 200
    ok(
        c.patch(
            f"{P}/stipends/{s['id']}",
            json={
                "earning_month": "2027-01-01",
                "expected_amount": "25000",
                "received_amount": "25000",
                "received_date": "2027-01-29",
                "confirmed": True,
            },
        )
    )
    assert dash(c, "2027-01")["spending"] == 100

    # With the stipend already confirmed, the renewal is assigned directly.
    ok(stipend(c, "2027-02-01", "25000", received_date="2027-01-31"), 201)
    clock[0] = date(2027, 2, 28)
    ok(c.post(P + "/subscriptions/process"))
    assert dash(c, "2027-02")["spending"] == 100
    clock[0] = date(2027, 3, 1)
    assert dash(c, "2027-03")["spending"] == 100
    assert charges(c) == ["2026-12-31", "2027-01-31", "2027-02-28"]


def test_subscription_choice_needs_a_payment_in_the_window(new_year_eve):
    c = new_year_eve
    assert sub(c, "2026-12-20", next_month_budget=True).status_code == 422
    unpaid = sub(c, "2026-12-31", next_month_budget=True, first_payment_made=False)
    assert unpaid.status_code == 422
    assert charges(c) == []


@pytest.mark.parametrize(
    "start, expected",
    [
        ("2026-12-31", ["2027-01-31", "2027-02-28", "2027-03-31", "2027-04-30"]),
        ("2027-12-31", ["2028-01-31", "2028-02-29", "2028-03-31", "2028-04-30"]),
        ("2027-01-30", ["2027-02-28", "2027-03-30", "2027-04-30", "2027-05-30"]),
    ],
)
def test_renewals_keep_the_date_across_short_months(client, clock, start, expected):
    clock[0] = date.fromisoformat(start)
    ok(sub(client, start), 201)
    for due in expected:
        assert listed(client)["next_charge"] == due
        clock[0] = date.fromisoformat(due)
        assert ok(client.post(P + "/subscriptions/process"))["generated"] == 1
        assert ok(client.post(P + "/subscriptions/process"))["generated"] == 0
    assert charges(client) == [start, *expected]


def test_old_thirty_day_charges_are_not_repeated_on_the_calendar_date(client, clock):
    clock[0] = date(2026, 12, 8)
    ok(sub(client, "2026-12-08"), 201)
    backup = ok(client.post(P + "/backups"))
    backup["version"] = 6
    tables = backup["tables"]
    for table in ("expenses", "subscriptions"):
        for row in tables[table]:
            row.pop("next_month_budget")
    first = date(2026, 12, 8)
    tables["subscriptions"][0]["first_billing_date"] = "2027-01-07"
    for i in range(1, 7):  # Up to 6 June, two days before the calendar date.
        day = (first + timedelta(days=30 * i)).isoformat()
        tables["expenses"].append({**tables["expenses"][0], "id": i + 1, "date": day})
        tables["subscription_occurrences"].append(
            {
                "id": i + 1,
                "subscription_id": tables["subscriptions"][0]["id"],
                "billing_date": day,
                "state": "generated",
                "expense_id": i + 1,
            }
        )
    clock[0] = date(2027, 6, 6)
    ok(restore(client, backup))
    assert listed(client)["next_charge"] == "2027-07-07"
    clock[0] = date(2027, 6, 30)
    assert ok(client.post(P + "/subscriptions/process"))["generated"] == 0
    clock[0] = date(2027, 7, 7)
    assert ok(client.post(P + "/subscriptions/process"))["generated"] == 1


def test_version_six_backup_restores_with_calendar_renewal(client, clock):
    clock[0] = date(2026, 12, 8)
    ok(sub(client, "2026-12-08"), 201)
    backup = ok(client.post(P + "/backups"))
    backup["version"] = 6
    for table in ("expenses", "subscriptions"):
        backup["tables"][table][0].pop("next_month_budget")
    backup["tables"]["subscriptions"][0]["first_billing_date"] = "2027-01-07"
    ok(restore(client, backup))
    assert listed(client)["next_charge"] == "2027-01-08"
    assert ok(client.get(P + "/expenses"))["items"][0]["next_month_budget"] is False


def test_current_backup_keeps_the_budget_choice(new_year_eve):
    c = new_year_eve
    ok(sub(c, "2026-12-31", next_month_budget=True), 201)
    backup = ok(c.post(P + "/backups"))
    assert backup["version"] == 7
    ok(restore(c, backup))
    assert dash(c, "2026-12")["paid_from_next_budget"] == 100
    assert listed(c)["next_month_budget"] is True
    backup["tables"]["expenses"][0]["next_month_budget"] = "yes"
    assert restore(c, backup).status_code == 422


def test_single_payment_is_active_until_its_paid_period_ends(client, clock):
    clock[0] = date(2026, 12, 26)
    ok(sub(client, "2026-12-26", name="Once", one_cycle=True), 201)
    ok(sub(client, "2026-12-26", name="Monthly", amount="50"), 201)
    once, monthly = listed(client, "Once"), listed(client, "Monthly")
    assert not once["inactive"] and once["next_charge"] is None
    assert once["paid_until"] == "2027-01-26"
    clock[0] = date(2027, 1, 26)
    assert not listed(client, "Once")["inactive"]
    clock[0] = date(2027, 1, 27)
    assert listed(client, "Once")["inactive"]
    assert not monthly["inactive"] and monthly["paid_until"] is None

    details = {
        k: once[k] for k in ("name", "amount", "category", "subcategory", "payment_method")
    }
    ok(
        client.patch(
            f"{P}/subscriptions/{once['id']}", json={**details, "one_cycle": False}
        )
    )
    once = listed(client, "Once")
    assert not once["inactive"] and once["next_charge"] == "2027-02-26"


def test_upcoming_single_payment_is_active_through_its_cycle(client, clock):
    clock[0] = date(2026, 12, 1)
    ok(
        client.post(
            P + "/subscriptions",
            json={
                "name": "Later",
                "amount": "99",
                "start_date": "2026-12-01",
                "first_billing_date": "2026-12-10",
                "subcategory": "Streaming",
                "payment_method": "UPI",
                "one_cycle": True,
            },
        ),
        201,
    )
    assert not listed(client)["inactive"] and listed(client)["paid_until"] is None
    clock[0] = date(2026, 12, 10)
    assert not listed(client)["inactive"]
    assert listed(client)["paid_until"] == "2027-01-10"
    clock[0] = date(2027, 1, 11)
    assert listed(client)["inactive"]


def test_migration_moves_only_uncharged_default_renewals(tmp_path):
    migration = import_module(
        "migrations.versions.0008_month_end_budget_calendar_renewals"
    )
    engine = sa.create_engine(f"sqlite:///{tmp_path / 'm.db'}")
    d = date
    rows = [
        # id, start, first, months, one_cycle, processed, expected first
        (1, d(2026, 12, 8), d(2027, 1, 7), 1, False, [d(2026, 12, 8)], d(2027, 1, 8)),
        (2, d(2026, 12, 26), d(2027, 1, 25), 1, True, [d(2026, 12, 26)], d(2027, 1, 25)),
        (3, d(2026, 12, 8), d(2027, 1, 7), 1, False,
         [d(2026, 12, 8), d(2027, 1, 7)], d(2027, 1, 7)),
        (4, d(2026, 11, 5), d(2026, 11, 22), 1, False, [d(2026, 11, 5)], d(2026, 11, 22)),
        (5, d(2026, 12, 1), d(2026, 12, 31), 1, False, [], d(2026, 12, 31)),
        (6, d(2026, 11, 30), d(2027, 2, 28), 3, False, [d(2026, 11, 30)], d(2027, 2, 28)),
    ]
    with engine.begin() as connection:
        connection.exec_driver_sql("CREATE TABLE expenses (id INTEGER PRIMARY KEY)")
        connection.exec_driver_sql(
            "CREATE TABLE subscriptions (id INTEGER PRIMARY KEY, start_date DATE,"
            " first_billing_date DATE, billing_months INTEGER, one_cycle BOOLEAN)"
        )
        connection.exec_driver_sql(
            "CREATE TABLE subscription_occurrences (subscription_id INTEGER, billing_date DATE)"
        )
        connection.exec_driver_sql("INSERT INTO expenses VALUES (1)")
        for i, start, first, months, one_cycle, processed, _ in rows:
            connection.exec_driver_sql(
                "INSERT INTO subscriptions VALUES (?,?,?,?,?)",
                (i, start.isoformat(), first.isoformat(), months, one_cycle),
            )
            for day in processed:
                connection.exec_driver_sql(
                    "INSERT INTO subscription_occurrences VALUES (?,?)",
                    (i, day.isoformat()),
                )
        with Operations.context(MigrationContext.configure(connection)):
            migration.upgrade()
        saved = dict(
            connection.exec_driver_sql(
                "SELECT id, first_billing_date FROM subscriptions"
            ).all()
        )
        assert saved == {row[0]: row[-1].isoformat() for row in rows}
        assert connection.exec_driver_sql(
            "SELECT next_month_budget FROM expenses"
        ).scalar() == 0
    engine.dispose()
