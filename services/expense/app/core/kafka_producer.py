import os
import json
import logging
from typing import Any, Dict, Optional
import uuid
from datetime import datetime, timezone
from confluent_kafka import Producer
from app.core.config import settings

logger = logging.getLogger(__name__)


class KafkaProducerWrapper:
    def __init__(self):
        # Configuration for confluent-kafka producer
        self.conf = {
            'bootstrap.servers': settings.KAFKA_BOOTSTRAP_SERVERS,
            'client.id': 'finflow-expense-producer'
        }
        self.producer = None
        self.pid = None

    def _get_producer(self):
        current_pid = os.getpid()
        if self.producer is None or self.pid != current_pid:
            try:
                self.producer = Producer(self.conf)
                self.pid = current_pid
                logger.info(f"Initialized Kafka producer for PID {current_pid}")
            except Exception as e:
                logger.error(f"Failed to create Kafka producer for PID {current_pid}: {e}")
                self.producer = None
                self.pid = None
        return self.producer

    def delivery_report(self, err, msg):
        """Called once for each message produced to indicate delivery result."""
        if err is not None:
            logger.error(f"Message delivery failed: {err}")
        else:
            logger.info(f"Message delivered to {msg.topic()} [{msg.partition()}] at offset {msg.offset()}")

    def publish_event(
        self,
        topic: str,
        event_type: str,
        payload: Dict[str, Any],
        correlation_id: Optional[str] = None
    ) -> bool:
        producer = self._get_producer()
        if producer is None:
            logger.warning("Kafka producer is not initialized, skipping event publish")
            return False
            
        event_id = str(uuid.uuid4())
        corr_id = correlation_id or str(uuid.uuid4())
        
        event = {
            "eventId": event_id,
            "eventType": event_type,
            "version": "1.0",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "context": {
                "correlationId": corr_id
            },
            "payload": payload
        }
        
        try:
            # Produce asynchronously
            key_val = payload.get("transactionId", payload.get("id"))
            key_bytes = str(key_val).encode('utf-8') if key_val else None
            
            producer.produce(
                topic,
                key=key_bytes,
                value=json.dumps(event).encode('utf-8'),
                callback=self.delivery_report
            )
            producer.poll(0)
            producer.flush() # Flush synchronous for local reliability
            return True
        except Exception as e:
            logger.error(f"Failed to publish event to Kafka: {e}")
            return False


kafka_producer = KafkaProducerWrapper()
