import asyncio
import logging
from aiokafka import AIOKafkaConsumer
import os

logger = logging.getLogger(__name__)

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")
BUDGET_TOPIC = os.getenv("BUDGET_TOPIC", "budget-exceeded")
FRAUD_TOPIC = os.getenv("FRAUD_TOPIC", "fraud-alert-raised")

async def consume_notifications():
    consumer = AIOKafkaConsumer(
        BUDGET_TOPIC,
        FRAUD_TOPIC,
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
        group_id="notification-service-group",
        enable_auto_commit=True,
    )
    await consumer.start()
    try:
        async for msg in consumer:
            topic = msg.topic
            payload = msg.value.decode("utf-8")
            if topic == BUDGET_TOPIC:
                logger.info("Received BudgetExceeded event: %s", payload)
            elif topic == FRAUD_TOPIC:
                logger.info("Received FraudAlertRaised event: %s", payload)
    finally:
        await consumer.stop()

def start_consumer_loop(loop: asyncio.AbstractEventLoop):
    loop.create_task(consume_notifications())
