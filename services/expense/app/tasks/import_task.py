import csv
from decimal import Decimal
import io
import logging
from datetime import datetime, timezone
import uuid
from celery import Celery
from app.core.config import settings
from app.core.database import SessionLocal
from app.core.kafka_producer import kafka_producer
from app.core.minio_client import minio_client
from app.models.expense import Category, Transaction

logger = logging.getLogger(__name__)

# Initialize Celery app
celery_app = Celery(
    "expense_tasks",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)


@celery_app.task(name="import_csv_task")
def import_csv_task(bucket_name: str, object_name: str, user_id: str) -> dict:
    """Background task to fetch transaction CSV from MinIO and process bulk inserts."""
    logger.info(f"Starting bulk CSV import for user {user_id} from {bucket_name}/{object_name}")
    
    db = SessionLocal()
    success_count = 0
    fail_count = 0
    errors = []

    try:
        # 1. Download file from MinIO
        response = minio_client.get_object(bucket_name, object_name)
        csv_data = response.read().decode('utf-8')
        response.close()
        response.release_conn()

        # 2. Parse CSV
        f = io.StringIO(csv_data)
        reader = csv.DictReader(f)
        
        for idx, row in enumerate(reader):
            try:
                amount_str = row.get("amount")
                currency = row.get("currency", "USD").strip().upper()
                merchant = row.get("merchant", "").strip()
                category_name = row.get("category", "General").strip()
                date_str = row.get("date")
                notes = row.get("notes", "").strip()

                if not amount_str or not merchant:
                    raise ValueError(f"Row {idx+1}: Missing amount or merchant field")

                amount = Decimal(amount_str)
                if amount <= 0:
                    raise ValueError(f"Row {idx+1}: Amount must be positive")

                # Parse date
                created_at = datetime.now(timezone.utc)
                if date_str:
                    try:
                        created_at = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                    except ValueError:
                        pass # Default to now if invalid format

                # Resolve category
                category = db.query(Category).filter(Category.name.ilike(category_name)).first()
                if not category:
                    category = Category(id=uuid.uuid4(), name=category_name)
                    db.add(category)
                    db.commit()
                    db.refresh(category)

                # Create Transaction
                tx_id = uuid.uuid4()
                db_tx = Transaction(
                    id=tx_id,
                    user_id=uuid.UUID(user_id),
                    amount=amount,
                    currency=currency,
                    category_id=category.id,
                    merchant_name=merchant,
                    notes=notes if notes else None,
                    created_at=created_at
                )
                db.add(db_tx)
                db.commit()

                # Publish Kafka event
                event_payload = {
                    "transactionId": str(tx_id),
                    "userId": user_id,
                    "amount": float(amount),
                    "currency": currency,
                    "merchant": merchant,
                    "category_id": str(category.id),
                    "date": created_at.isoformat(),
                    "notes": notes
                }
                kafka_producer.publish_event(
                    topic=settings.KAFKA_TOPIC_TRANSACTION_CREATED,
                    event_type="TransactionCreated",
                    payload=event_payload
                )

                success_count += 1
            except Exception as row_err:
                db.rollback()
                fail_count += 1
                row_error = f"Row {idx+1} failed: {str(row_err)}"
                logger.error(row_error)
                errors.append(row_error)

    except Exception as e:
        logger.error(f"Failed to execute CSV import task: {e}")
        return {"status": "FAILED", "error": str(e)}
    finally:
        db.close()

    result = {
        "status": "COMPLETED",
        "processed": success_count,
        "failed": fail_count,
        "errors": errors
    }
    logger.info(f"Finished CSV import task: {result}")
    return result
