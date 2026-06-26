import io
import json
from typing import List, Optional
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from fastapi import APIRouter, Depends, Header, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session
import redis
from app.core.config import settings
from app.core.database import get_db
from app.core.grpc_client import validate_user_id
from app.core.kafka_producer import kafka_producer
from app.core.minio_client import minio_client
from app.core.security import CurrentUser, get_current_user
from app.models.expense import Category, Transaction
from app.schemas.expense import (
    CategoryCreate,
    CategoryResponse,
    TransactionCreate,
    TransactionResponse,
    TransactionUpdate,
)
from app.tasks.import_task import import_csv_task

router = APIRouter()

# Initialize Redis client for idempotency caching
redis_client = redis.Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    decode_responses=True
)


@router.post("/categories", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(
    category_in: CategoryCreate,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user)
):
    """Create a new transaction category."""
    # Enforce role checking if needed (e.g. only ADMIN can create categories, or any user)
    existing = db.query(Category).filter(Category.name.ilike(category_in.name)).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category already exists",
        )
    category = Category(id=uuid.uuid4(), name=category_in.name)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


@router.get("/categories", response_model=List[CategoryResponse])
def list_categories(
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user)
):
    """Retrieve all transaction categories."""
    return db.query(Category).order_by(Category.name.asc()).all()


@router.post("", status_code=status.HTTP_201_CREATED)
def create_expense(
    expense_in: TransactionCreate,
    x_idempotency_key: Optional[str] = Header(None, alias="X-Idempotency-Key"),
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user)
):
    """Create a transaction, enforce idempotency, and publish an ExpenseCreated event."""
    
    # 1. Enforce Idempotency Key
    if not x_idempotency_key:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="X-Idempotency-Key header is required",
        )
        
    try:
        uuid.UUID(x_idempotency_key)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="X-Idempotency-Key must be a valid UUID v4",
        )

    redis_key = f"idempotency:{x_idempotency_key}"
    
    # Check if key is already processed or processing
    cached_response = redis_client.get(redis_key)
    if cached_response:
        if cached_response == "PROCESSING":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Request with this idempotency key is already processing",
            )
        # Return cached response
        return json.loads(cached_response)

    # Lock idempotency key in Redis
    redis_client.set(redis_key, "PROCESSING", ex=60) # 1m lock

    try:
        # 2. Synchronous gRPC check with Auth Service
        user_validation = validate_user_id(current_user.id)
        if not user_validation.get("exists"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User does not exist in the identity registry",
            )
        if not user_validation.get("is_active"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User account is deactivated",
            )

        # 3. Validate Category
        category = db.query(Category).filter(Category.id == expense_in.category_id).first()
        if not category:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Category not found",
            )

        # 4. Insert Transaction (composite PK handles partitioning)
        tx_id = uuid.uuid4()
        created_at = expense_in.date or datetime.now(timezone.utc)
        
        db_tx = Transaction(
            id=tx_id,
            user_id=uuid.UUID(current_user.id),
            amount=expense_in.amount,
            currency=expense_in.currency.upper(),
            category_id=expense_in.category_id,
            merchant_name=expense_in.merchant,
            notes=expense_in.notes,
            idempotency_key=x_idempotency_key,
            created_at=created_at
        )
        db.add(db_tx)
        db.commit()

        # 5. Publish Kafka Event
        event_payload = {
            "transactionId": str(tx_id),
            "userId": current_user.id,
            "amount": float(expense_in.amount),
            "currency": expense_in.currency.upper(),
            "merchant": expense_in.merchant,
            "category_id": str(expense_in.category_id),
            "date": created_at.isoformat(),
            "notes": expense_in.notes
        }
        
        kafka_producer.publish_event(
            topic=settings.KAFKA_TOPIC_TRANSACTION_CREATED,
            event_type="TransactionCreated",
            payload=event_payload
        )

        # 6. Build and cache response
        response_payload = {
            "id": str(tx_id),
            "status": "PROCESSING",
            "link": f"/api/v1/expenses/{str(tx_id)}"
        }
        
        redis_client.set(redis_key, json.dumps(response_payload), ex=24 * 60 * 60) # 24h TTL
        return response_payload

    except Exception as e:
        # Unlock on failure so user can try again
        redis_client.delete(redis_key)
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred during transaction ingestion: {str(e)}"
        )


@router.patch("/{id}", response_model=TransactionResponse)
def update_expense(
    id: uuid.UUID,
    expense_update: TransactionUpdate,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user)
):
    """Modify an existing transaction and publish an ExpenseUpdated event."""
    # Find transaction (since we partition, a lookup by PK requires date, but we can query by ID since ID index spans partitions)
    tx = db.query(Transaction).filter(Transaction.id == id).first()
    if not tx:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found",
        )
        
    # Enforce Owner Authorization
    if str(tx.user_id) != current_user.id and "ADMIN" not in current_user.roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permissions to modify this transaction",
        )

    # Perform updates
    update_data = expense_update.model_dump(exclude_unset=True)
    if "merchant" in update_data:
        tx.merchant_name = update_data["merchant"]
    if "amount" in update_data:
        tx.amount = update_data["amount"]
    if "currency" in update_data:
        tx.currency = update_data["currency"].upper()
    if "category_id" in update_data:
        category = db.query(Category).filter(Category.id == update_data["category_id"]).first()
        if not category:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Category not found",
            )
        tx.category_id = update_data["category_id"]
    if "notes" in update_data:
        tx.notes = update_data["notes"]

    db.commit()
    db.refresh(tx)

    # Publish Kafka update event
    event_payload = {
        "transactionId": str(tx.id),
        "userId": str(tx.user_id),
        "amount": float(tx.amount),
        "currency": tx.currency,
        "merchant": tx.merchant_name,
        "category_id": str(tx.category_id),
        "date": tx.created_at.isoformat(),
        "notes": tx.notes
    }
    
    kafka_producer.publish_event(
        topic=settings.KAFKA_TOPIC_TRANSACTION_UPDATED,
        event_type="TransactionUpdated",
        payload=event_payload
    )

    return tx


@router.get("/{id}", response_model=TransactionResponse)
def get_expense(
    id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user)
):
    """Retrieve transaction details by ID."""
    tx = db.query(Transaction).filter(Transaction.id == id).first()
    if not tx:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found",
        )
    if str(tx.user_id) != current_user.id and "ADMIN" not in current_user.roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    return tx


@router.post("/import", status_code=status.HTTP_202_ACCEPTED)
def import_expenses(
    file: UploadFile = File(...),
    current_user: CurrentUser = Depends(get_current_user)
):
    """Upload bulk transactions CSV to MinIO and trigger dynamic Celery worker parsing."""
    if not file.filename.endswith(".csv"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only CSV files are supported",
        )

    file_content = file.file.read()
    file_size = len(file_content)
    
    # Upload to MinIO
    object_name = f"{current_user.id}/{uuid.uuid4()}.csv"
    data_stream = io.BytesIO(file_content)
    
    try:
        minio_client.put_object(
            bucket_name=settings.KAFKA_TOPIC_TRANSACTION_CREATED.split(".")[0], # maps to bucket
            object_name=object_name,
            data=data_stream,
            length=file_size,
            content_type="text/csv"
        )
    except Exception as e:
        # If bucket didn't exist or other error, fallback to config bucket
        try:
            minio_client.put_object(
                bucket_name=settings.MINIO_BUCKET_NAME,
                object_name=object_name,
                data=io.BytesIO(file_content),
                length=file_size,
                content_type="text/csv"
            )
            bucket_name = settings.MINIO_BUCKET_NAME
        except Exception as inner_e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"MinIO Upload failed: {str(inner_e)}"
            )
    else:
        bucket_name = settings.KAFKA_TOPIC_TRANSACTION_CREATED.split(".")[0]

    # Trigger Celery Task
    task = import_csv_task.delay(bucket_name, object_name, current_user.id)
    
    return {
        "task_id": task.id,
        "status": "QUEUED",
        "link": f"/api/v1/expenses/import/status/{task.id}"
    }


@router.get("/import/status/{task_id}")
def get_import_status(
    task_id: str,
    current_user: CurrentUser = Depends(get_current_user)
):
    """Query current status of background Celery bulk import."""
    task_result = import_csv_task.AsyncResult(task_id)
    state = task_result.state
    
    response = {
        "task_id": task_id,
        "status": state,
        "result": None
    }
    
    if state == "SUCCESS":
        response["result"] = task_result.result
    elif state == "FAILURE":
        response["result"] = {"error": str(task_result.result)}
        
    return response
