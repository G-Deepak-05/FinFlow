from decimal import Decimal
import json
import logging
import threading
import uuid
from confluent_kafka import Consumer, KafkaError
from app.core.config import settings
from app.core.database import SessionLocal
from app.core.kafka_producer import kafka_producer
from app.models.budget import Budget

logger = logging.getLogger(__name__)


class BudgetEventConsumer:
    def __init__(self):
        self.conf = {
            'bootstrap.servers': settings.KAFKA_BOOTSTRAP_SERVERS,
            'group.id': settings.KAFKA_CONSUMER_GROUP,
            'auto.offset.reset': 'earliest',
            'enable.auto.commit': True
        }
        self.consumer = None
        self.running = False
        self.thread = None

    def start(self):
        """Start the background consumer loop in a separate thread."""
        self.running = True
        try:
            self.consumer = Consumer(self.conf)
            self.consumer.subscribe([settings.KAFKA_TOPIC_TRANSACTION_CREATED])
            logger.info(f"Subscribed to topic {settings.KAFKA_TOPIC_TRANSACTION_CREATED}")
        except Exception as e:
            logger.error(f"Failed to initialize Kafka consumer: {e}")
            return

        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()
        logger.info("Kafka consumer background thread started")

    def stop(self):
        """Stop the background consumer loop."""
        self.running = False
        if self.consumer:
            self.consumer.close()
        logger.info("Kafka consumer background thread stopped")

    def _run_loop(self):
        while self.running:
            try:
                msg = self.consumer.poll(1.0)
                if msg is None:
                    continue
                if msg.error():
                    if msg.error().code() == KafkaError._PARTITION_EOF:
                        continue
                    else:
                        logger.error(f"Kafka consumer error: {msg.error()}")
                        continue

                # Parse event
                event_data = json.loads(msg.value().decode('utf-8'))
                event_type = event_data.get("eventType")
                
                if event_type == "TransactionCreated":
                    self._process_transaction_created(event_data)

            except Exception as e:
                logger.error(f"Error in consumer execution loop: {e}")

    def _process_transaction_created(self, event_data: dict):
        payload = event_data.get("payload", {})
        correlation_id = event_data.get("context", {}).get("correlationId")
        
        user_id = payload.get("userId")
        amount = payload.get("amount")
        category_id = payload.get("category_id")
        transaction_id = payload.get("transactionId")
        
        if not user_id or amount is None or not category_id:
            logger.warning(f"Malformed TransactionCreated event payload: {payload}")
            return

        logger.info(f"Processing transaction created event: {transaction_id} for user {user_id} with amount {amount}")

        # Start database session
        db = SessionLocal()
        try:
            # Query active budgets matching user and category
            budgets = db.query(Budget).filter(
                Budget.user_id == uuid.UUID(str(user_id)),
                Budget.category_id == uuid.UUID(str(category_id))
            ).all()

            for budget in budgets:
                previous_spent = budget.current_spent
                budget.current_spent += Decimal(str(amount))
                db.commit()
                db.refresh(budget)
                
                logger.info(f"Updated budget {budget.id} spent from {previous_spent} to {budget.current_spent} (Limit: {budget.limit_amount})")

                # Check breach
                if budget.current_spent > budget.limit_amount:
                    logger.warning(f"Budget breached! Budget {budget.id} current spent {budget.current_spent} exceeds limit {budget.limit_amount}")
                    
                    # Publish BudgetBreached event
                    breach_payload = {
                        "budgetId": str(budget.id),
                        "userId": str(user_id),
                        "categoryId": str(category_id),
                        "limitAmount": float(budget.limit_amount),
                        "currentSpent": float(budget.current_spent),
                        "transactionId": transaction_id
                    }
                    
                    kafka_producer.publish_event(
                        topic=settings.KAFKA_TOPIC_BUDGET_BREACHED,
                        event_type="BudgetBreached",
                        payload=breach_payload,
                        correlation_id=correlation_id
                    )
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to update budget state: {e}")
        finally:
            db.close()


budget_event_consumer = BudgetEventConsumer()
