import os
import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Add app to path
sys.path.append(str(Path(__file__).resolve().parents[2]))

from app.core.config import settings
from app.core.database import Base, get_db
from app.core.security import get_current_user, CurrentUser
from app.main import app

# Create SQLAlchemy engine for testing
engine = create_engine(settings.SQLALCHEMY_DATABASE_URI)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    # Run Alembic migrations programmatically
    from alembic.config import Config
    from alembic import command
    
    original_cwd = os.getcwd()
    os.chdir(str(Path(__file__).resolve().parents[2]))
    
    # Drop existing tables to ensure a clean slate
    with engine.connect() as conn:
        conn.execute(text("DROP TABLE IF EXISTS budgets CASCADE;"))
        conn.execute(text("DROP TABLE IF EXISTS alembic_version CASCADE;"))
        conn.commit()

    alembic_cfg = Config("alembic.ini")
    command.upgrade(alembic_cfg, "head")
    
    os.chdir(original_cwd)
    yield


@pytest.fixture
def db():
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(autouse=True)
def mock_consumer_thread(monkeypatch):
    """Prevent budget_event_consumer from spawning background Kafka threads during API tests."""
    monkeypatch.setattr("app.kafka_consumer.budget_event_consumer.start", lambda: None)
    monkeypatch.setattr("app.kafka_consumer.budget_event_consumer.stop", lambda: None)


@pytest.fixture
def mock_kafka(monkeypatch):
    published_events = []
    class MockKafkaProducer:
        def publish_event(self, topic, event_type, payload, correlation_id=None):
            published_events.append({
                "topic": topic,
                "event_type": event_type,
                "payload": payload,
                "correlation_id": correlation_id
            })
            return True
            
    mock_producer = MockKafkaProducer()
    monkeypatch.setattr("app.kafka_consumer.kafka_producer", mock_producer)
    return published_events


@pytest.fixture
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass
            
    # Standard test user ID
    test_user = CurrentUser(user_id="d3b07384-d113-4ec6-a5d9-c0c20177cf03", roles=["USER"])
    def override_current_user():
        return test_user

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_current_user
    
    with TestClient(app) as c:
        yield c
        
    app.dependency_overrides.clear()
