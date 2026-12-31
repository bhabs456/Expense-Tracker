from app import main


def trip_payload(**changes):
    payload = {
        "name": "Goa",
        "destination": "Goa",
        "start_date": "2027-03-10",
        "end_date": "2027-03-12",
        "budget": "10000.00",
        "notes": "",
        "status": "planned",
    }
    payload.update(changes)
    return payload


def test_trip_validation_and_regular_and_savings_pins(client):
    response = client.post("/api/v1/trips", json=trip_payload())
    assert response.status_code == 201
    trip_id = response.json()["id"]

    bad = client.post(
        "/api/v1/trips",
        json=trip_payload(name="Bad", end_date="2027-03-09"),
    )
    assert bad.status_code == 422

    expense = client.post(
        "/api/v1/expenses/batch",
        json={
            "items": [
                {
                    "amount": "2000.00",
                    "date": "2027-03-11",
                    "category": "Food & Drinks",
                    "subcategory": "Restaurants & Cafés",
                    "payment_method": "UPI",
                    "notes": "Hotel",
                    "trip_id": trip_id,
                }
            ]
        },
    )
    assert expense.status_code == 201

    saving = client.post(
        "/api/v1/savings/transactions",
        json={
            "amount": "500.00",
            "date": "2027-03-11",
            "category": "Food & Drinks",
            "subcategory": "Street Food, Snacks & Beverages",
            "payment_method": "UPI",
            "notes": "Trip snack",
            "type": "debit",
            "trip_id": trip_id,
            "confirm_negative_savings": True,
        },
    )
    assert saving.status_code == 201

    detail = client.get(f"/api/v1/trips/{trip_id}")
    assert detail.status_code == 200
    assert detail.json()["net_regular_spending"] == 2000.0
    assert detail.json()["net_savings_funded_spending"] == 500.0
    assert detail.json()["net_trip_cost"] == 2500.0
    assert detail.json()["total_spent"] == 2500.0
    assert detail.json()["actual_cost"] == 2500.0


def test_trip_refund_and_safe_delete(client):
    trip_id = client.post("/api/v1/trips", json=trip_payload()).json()["id"]
    expense = client.post(
        "/api/v1/expenses/batch",
        json={
            "items": [
                {
                    "amount": "1000.00",
                    "date": "2027-03-11",
                    "category": "Transport",
                    "subcategory": "Bus & Public Transport",
                    "payment_method": "UPI",
                    "notes": "Ticket",
                    "trip_id": trip_id,
                }
            ]
        },
    ).json()["items"][0]

    refund = client.post(
        f"/api/v1/expenses/{expense['id']}/refunds",
        json={"amount": "200.00", "date": "2027-03-12", "notes": "Refund"},
    )
    assert refund.status_code == 201

    detail = client.get(f"/api/v1/trips/{trip_id}")
    assert detail.json()["refund_total"] == 200.0
    assert detail.json()["net_trip_cost"] == 800.0
    assert detail.json()["total_spent"] == 1000.0
    assert detail.json()["actual_cost"] == 800.0

    deleted = client.delete(f"/api/v1/trips/{trip_id}?confirm=true")
    assert deleted.status_code == 200
    history = client.get("/api/v1/expenses")
    assert history.status_code == 200
    assert history.json()["items"][0]["trip_id"] is None


def test_invalid_trip_id_is_rejected(client):
    response = client.post(
        "/api/v1/expenses/batch",
        json={
            "items": [
                {
                    "amount": "100.00",
                    "date": "2027-03-11",
                    "category": "Food & Drinks",
                    "subcategory": "Restaurants & Cafés",
                    "payment_method": "UPI",
                    "notes": "",
                    "trip_id": 999,
                }
            ]
        },
    )
    assert response.status_code == 404


def test_duplicate_savings_debits_require_confirmation(client):
    trip_id = client.post("/api/v1/trips", json=trip_payload()).json()["id"]
    payload = {
        "amount": "125.50",
        "date": "2027-03-11",
        "category": "Food & Drinks",
        "subcategory": "Restaurants & Cafés",
        "payment_method": "UPI",
        "notes": "Duplicate savings debit",
        "type": "debit",
        "trip_id": trip_id,
        "confirm_negative_savings": True,
    }
    first = client.post("/api/v1/savings/transactions", json=payload)
    assert first.status_code == 201
    duplicate = client.post("/api/v1/savings/transactions", json=payload)
    assert duplicate.status_code == 409
    assert duplicate.json()["detail"]["code"] == "duplicates"
    confirmed = client.post(
        "/api/v1/savings/transactions",
        json={**payload, "confirm_duplicates": True},
    )
    assert confirmed.status_code == 201


def test_batch_savings_debits_require_confirmation(client):
    trip_id = client.post("/api/v1/trips", json=trip_payload()).json()["id"]
    row = {
        "amount": "75.25",
        "date": "2027-03-11",
        "category": "Food & Drinks",
        "subcategory": "Restaurants & Cafés",
        "payment_method": "UPI",
        "notes": "Batch duplicate",
        "trip_id": trip_id,
        "savings_funded": True,
    }
    first = client.post(
        "/api/v1/expenses/batch",
        json={"items": [row], "confirm_negative_savings": True},
    )
    assert first.status_code == 201
    duplicate = client.post(
        "/api/v1/expenses/batch",
        json={"items": [row], "confirm_negative_savings": True},
    )
    assert duplicate.status_code == 409
    assert duplicate.json()["detail"]["code"] == "duplicates"


def test_trip_backup_restore_preserves_trip_pins(client):
    trip_id = client.post("/api/v1/trips", json=trip_payload()).json()["id"]
    expense = client.post(
        "/api/v1/expenses/batch",
        json={
            "items": [
                {
                    "amount": "900.00",
                    "date": "2027-03-11",
                    "category": "Transport",
                    "subcategory": "Bus & Public Transport",
                    "payment_method": "UPI",
                    "notes": "Backup pin",
                    "trip_id": trip_id,
                }
            ]
        },
    ).json()["items"][0]

    backup = client.post("/api/v1/backups").json()
    assert backup["version"] == 6
    assert "trips" in backup["tables"]

    restored = client.post(
        "/api/v1/backups/restore",
        json={"confirmation": "RESTORE", "backup": backup},
    )
    assert restored.status_code == 200
    history = client.get("/api/v1/expenses").json()["items"]
    assert history[0]["trip_id"] == trip_id


def test_backup_restores_trips_with_and_without_a_budget(client):
    client.post("/api/v1/trips", json=trip_payload())
    created = client.post(
        "/api/v1/trips", json=trip_payload(name="Open", budget=None, end_date=None)
    )
    assert created.status_code == 201

    backup = client.post("/api/v1/backups").json()
    restored = client.post(
        "/api/v1/backups/restore",
        json={"confirmation": "RESTORE", "backup": backup},
    )

    assert restored.status_code == 200, restored.json()
    trips = {t["name"]: t for t in client.get("/api/v1/trips").json()}
    assert trips["Open"]["budget"] is None
    assert trips["Open"]["end_date"] is None
    assert trips["Goa"]["budget"] == 10000


def test_restore_rejects_a_missing_required_amount(client):
    client.post(
        "/api/v1/expenses/batch",
        json={
            "items": [
                {
                    "amount": "900.00",
                    "date": "2027-03-11",
                    "category": "Transport",
                    "subcategory": "Metro",
                    "payment_method": "UPI",
                }
            ]
        },
    )
    backup = client.post("/api/v1/backups").json()
    backup["tables"]["expenses"][0]["amount"] = None

    restored = client.post(
        "/api/v1/backups/restore",
        json={"confirmation": "RESTORE", "backup": backup},
    )

    assert restored.status_code == 422
    assert "expenses.amount is required" in restored.json()["detail"]
    assert client.get("/api/v1/expenses").json()["items"][0]["amount"] == 900
