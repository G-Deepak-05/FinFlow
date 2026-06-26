import json
import uuid
from datetime import datetime, timezone
import pytest
from fastapi import status
from app.models.expense import Category, Transaction

def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["status"] == "healthy"


def test_create_category(client, db):
    payload = {"name": "Travel"}
    response = client.post("/api/v1/expenses/categories", json=payload)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["name"] == "Travel"
    assert "id" in data

    # Verify db entry
    cat = db.query(Category).filter(Category.name == "Travel").first()
    assert cat is not None
    assert str(cat.id) == data["id"]


def test_list_categories(client, db):
    # Setup some categories
    db.add(Category(id=uuid.uuid4(), name="Food"))
    db.add(Category(id=uuid.uuid4(), name="Rent"))
    db.commit()

    response = client.get("/api/v1/expenses/categories")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    names = [c["name"] for c in data]
    assert "Food" in names
    assert "Rent" in names


def test_create_expense(client, db, mock_kafka):
    # Setup category
    cat_id = uuid.uuid4()
    db.add(Category(id=cat_id, name="Entertainment"))
    db.commit()

    idempotency_key = str(uuid.uuid4())
    payload = {
        "amount": 49.99,
        "currency": "USD",
        "category_id": str(cat_id),
        "merchant": "Netflix",
        "notes": "Monthly sub",
        "date": datetime.now(timezone.utc).isoformat()
    }
    
    headers = {"X-Idempotency-Key": idempotency_key}
    response = client.post("/api/v1/expenses", json=payload, headers=headers)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["status"] == "PROCESSING"
    assert "id" in data
    assert "link" in data

    # Verify DB entry
    tx_id = uuid.UUID(data["id"])
    tx = db.query(Transaction).filter(Transaction.id == tx_id).first()
    assert tx is not None
    assert float(tx.amount) == 49.99
    assert tx.merchant_name == "Netflix"
    assert tx.idempotency_key == idempotency_key

    # Verify Kafka Event
    assert len(mock_kafka) == 1
    event = mock_kafka[0]
    assert event["event_type"] == "TransactionCreated"
    assert event["payload"]["transactionId"] == data["id"]
    assert event["payload"]["amount"] == 49.99
    assert event["payload"]["merchant"] == "Netflix"


def test_create_expense_idempotency(client, db, mock_kafka):
    cat_id = uuid.uuid4()
    db.add(Category(id=cat_id, name="Utilities"))
    db.commit()

    idempotency_key = str(uuid.uuid4())
    payload = {
        "amount": 100.00,
        "currency": "USD",
        "category_id": str(cat_id),
        "merchant": "Electric Co",
        "date": datetime.now(timezone.utc).isoformat()
    }
    
    headers = {"X-Idempotency-Key": idempotency_key}
    
    # First request
    r1 = client.post("/api/v1/expenses", json=payload, headers=headers)
    assert r1.status_code == status.HTTP_201_CREATED
    d1 = r1.json()

    # Second duplicate request
    r2 = client.post("/api/v1/expenses", json=payload, headers=headers)
    assert r2.status_code == status.HTTP_201_CREATED
    d2 = r2.json()

    # Ensure responses are identical
    assert d1 == d2

    # Ensure only 1 record exists in DB
    txs = db.query(Transaction).filter(Transaction.idempotency_key == idempotency_key).all()
    assert len(txs) == 1

    # Ensure only 1 event was published
    assert len(mock_kafka) == 1


def test_update_expense(client, db, mock_kafka):
    cat_id1 = uuid.uuid4()
    cat_id2 = uuid.uuid4()
    db.add(Category(id=cat_id1, name="Old Cat"))
    db.add(Category(id=cat_id2, name="New Cat"))
    
    tx_id = uuid.uuid4()
    test_user_id = uuid.UUID("d3b07384-d113-4ec6-a5d9-c0c20177cf03")
    db.add(Transaction(
        id=tx_id,
        user_id=test_user_id,
        amount=15.00,
        currency="USD",
        category_id=cat_id1,
        merchant_name="Old Merchant",
        created_at=datetime.now(timezone.utc)
    ))
    db.commit()

    # Perform PATCH update
    update_payload = {
        "amount": 20.00,
        "merchant": "New Merchant",
        "category_id": str(cat_id2),
        "notes": "Updated notes"
    }
    response = client.patch(f"/api/v1/expenses/{tx_id}", json=update_payload)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert float(data["amount"]) == 20.00
    assert data["merchant_name"] == "New Merchant"
    assert data["category_id"] == str(cat_id2)
    assert data["notes"] == "Updated notes"

    # Verify event published
    assert len(mock_kafka) == 1
    event = mock_kafka[0]
    assert event["event_type"] == "TransactionUpdated"
    assert event["payload"]["amount"] == 20.00
    assert event["payload"]["merchant"] == "New Merchant"


def test_import_expenses_trigger(client, mock_minio):
    csv_content = (
        "amount,currency,merchant,category,date,notes\n"
        "10.50,USD,Starbucks,Food,2026-06-26T12:00:00Z,Coffee\n"
        "45.00,USD,Uber,Travel,2026-06-26T13:00:00Z,Ride home\n"
    )
    
    files = {"file": ("expenses.csv", csv_content, "text/csv")}
    response = client.post("/api/v1/expenses/import", files=files)
    assert response.status_code == status.HTTP_202_ACCEPTED
    data = response.json()
    assert "task_id" in data
    assert data["status"] == "QUEUED"

    # Verify upload was sent to MinIO
    uploaded_keys = list(mock_minio.keys())
    assert len(uploaded_keys) == 1
    bucket_file = uploaded_keys[0]
    assert bucket_file.startswith("finflow/") # checks correct bucket path
    assert csv_content.encode('utf-8') in mock_minio.values()
