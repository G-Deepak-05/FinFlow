import uuid
from decimal import Decimal
import pytest
from fastapi import status
from app.models.budget import Budget
from app.kafka_consumer import budget_event_consumer

def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["status"] == "healthy"


def test_create_budget(client, db):
    cat_id = uuid.uuid4()
    payload = {
        "category_id": str(cat_id),
        "limit_amount": 250.00,
        "period": "monthly"
    }
    response = client.post("/api/v1/budgets", json=payload)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["category_id"] == str(cat_id)
    assert float(data["limit_amount"]) == 250.00
    assert data["period"] == "monthly"
    assert float(data["current_spent"]) == 0.0

    # Verify db entry
    bud = db.query(Budget).filter(Budget.category_id == cat_id).first()
    assert bud is not None
    assert float(bud.limit_amount) == 250.00


def test_create_duplicate_budget(client, db):
    cat_id = uuid.uuid4()
    payload = {
        "category_id": str(cat_id),
        "limit_amount": 100.00,
        "period": "monthly"
    }
    # Create once
    r1 = client.post("/api/v1/budgets", json=payload)
    assert r1.status_code == status.HTTP_201_CREATED

    # Create again
    r2 = client.post("/api/v1/budgets", json=payload)
    assert r2.status_code == status.HTTP_400_BAD_REQUEST
    assert "Budget already exists" in r2.json()["detail"]


def test_get_user_budgets(client, db):
    user_id = uuid.UUID("d3b07384-d113-4ec6-a5d9-c0c20177cf03")
    cat1 = uuid.uuid4()
    cat2 = uuid.uuid4()
    db.add(Budget(id=uuid.uuid4(), user_id=user_id, category_id=cat1, limit_amount=150.00, period="monthly"))
    db.add(Budget(id=uuid.uuid4(), user_id=user_id, category_id=cat2, limit_amount=300.00, period="monthly"))
    db.commit()

    response = client.get(f"/api/v1/budgets/user/{user_id}")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 2
    limits = [float(b["limit_amount"]) for b in data]
    assert 150.00 in limits
    assert 300.00 in limits


def test_get_budget_by_id(client, db):
    user_id = uuid.UUID("d3b07384-d113-4ec6-a5d9-c0c20177cf03")
    cat_id = uuid.uuid4()
    bud_id = uuid.uuid4()
    db.add(Budget(id=bud_id, user_id=user_id, category_id=cat_id, limit_amount=500.00, period="weekly"))
    db.commit()

    response = client.get(f"/api/v1/budgets/{bud_id}")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == str(bud_id)
    assert float(data["limit_amount"]) == 500.00
    assert data["period"] == "weekly"


def test_get_budget_unauthorized(client, db):
    # Create budget for another user
    other_user_id = uuid.uuid4()
    cat_id = uuid.uuid4()
    bud_id = uuid.uuid4()
    db.add(Budget(id=bud_id, user_id=other_user_id, category_id=cat_id, limit_amount=500.00, period="weekly"))
    db.commit()

    # Try retrieving by ID (not admin, user_id mismatch)
    response = client.get(f"/api/v1/budgets/{bud_id}")
    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_kafka_consumer_expense_event_processed(db, mock_kafka, monkeypatch):
    user_id = "d3b07384-d113-4ec6-a5d9-c0c20177cf03"
    cat_id = str(uuid.uuid4())
    bud_id = uuid.uuid4()
    
    # Setup database with budget
    db.add(Budget(
        id=bud_id,
        user_id=uuid.UUID(user_id),
        category_id=uuid.UUID(cat_id),
        limit_amount=Decimal("100.00"),
        current_spent=Decimal("0.00"),
        period="monthly"
    ))
    db.commit()
    
    monkeypatch.setattr("app.kafka_consumer.SessionLocal", lambda: db)
    monkeypatch.setattr(db, "close", lambda: None)

    # 1. Process standard transaction event within limit
    tx_id_1 = str(uuid.uuid4())
    event_1 = {
        "eventId": str(uuid.uuid4()),
        "eventType": "TransactionCreated",
        "context": {
            "correlationId": "corr-1"
        },
        "payload": {
            "transactionId": tx_id_1,
            "userId": user_id,
            "amount": 40.00,
            "currency": "USD",
            "category_id": cat_id,
            "merchant": "Safeway",
            "date": "2026-06-26T12:00:00Z"
        }
    }
    
    # Directly invoke process event logic
    budget_event_consumer._process_transaction_created(event_1)

    # Assert budget updated in DB
    bud = db.query(Budget).filter(Budget.id == bud_id).first()
    assert float(bud.current_spent) == 40.00

    # No kafka breach event published
    assert len(mock_kafka) == 0

    # 2. Process second transaction triggering breach
    tx_id_2 = str(uuid.uuid4())
    event_2 = {
        "eventId": str(uuid.uuid4()),
        "eventType": "TransactionCreated",
        "context": {
            "correlationId": "corr-2"
        },
        "payload": {
            "transactionId": tx_id_2,
            "userId": user_id,
            "amount": 75.50,
            "currency": "USD",
            "category_id": cat_id,
            "merchant": "Whole Foods",
            "date": "2026-06-26T13:00:00Z"
        }
    }
    
    budget_event_consumer._process_transaction_created(event_2)

    # Assert budget updated in DB
    db.refresh(bud)
    assert float(bud.current_spent) == 115.50

    # Kafka breach event published!
    assert len(mock_kafka) == 1
    breach = mock_kafka[0]
    assert breach["event_type"] == "BudgetBreached"
    assert breach["correlation_id"] == "corr-2"
    assert breach["payload"]["budgetId"] == str(bud_id)
    assert breach["payload"]["userId"] == user_id
    assert breach["payload"]["limitAmount"] == 100.00
    assert breach["payload"]["currentSpent"] == 115.50
    assert breach["payload"]["transactionId"] == tx_id_2
