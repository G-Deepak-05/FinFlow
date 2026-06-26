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
    
    # We must ensure we run from the correct directory so alembic.ini is found
    original_cwd = os.getcwd()
    os.chdir(str(Path(__file__).resolve().parents[2]))
    
    # Drop existing tables to ensure a clean slate
    with engine.connect() as conn:
        conn.execute(text("DROP TABLE IF EXISTS transactions CASCADE;"))
        conn.execute(text("DROP TABLE IF EXISTS categories CASCADE;"))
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


@pytest.fixture
def mock_redis(monkeypatch):
    class MockRedis:
        def __init__(self, *args, **kwargs):
            self.data = {}
            
        def get(self, name):
            return self.data.get(name)
            
        def set(self, name, value, ex=None, px=None, nx=False, xx=False, keepttl=False):
            self.data[name] = str(value)
            return True
            
        def delete(self, *names):
            for name in names:
                self.data.pop(name, None)
            return True

    mock_client = MockRedis()
    monkeypatch.setattr("app.api.v1.expense.redis_client", mock_client)
    return mock_client


@pytest.fixture
def mock_grpc_user(monkeypatch):
    mock_response = {"exists": True, "is_active": True, "roles": ["USER"]}
    monkeypatch.setattr("app.api.v1.expense.validate_user_id", lambda user_id: mock_response)
    return mock_response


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
    monkeypatch.setattr("app.api.v1.expense.kafka_producer", mock_producer)
    return published_events


@pytest.fixture
def mock_minio(monkeypatch):
    uploaded_files = {}
    class MockMinioClient:
        def put_object(self, bucket_name, object_name, data, length, content_type=None):
            uploaded_files[f"{bucket_name}/{object_name}"] = data.read()
            return True
            
        def get_object(self, bucket_name, object_name):
            class MockResponse:
                def __init__(self, content):
                    self.content = content
                def read(self):
                    return self.content
                def close(self):
                    pass
                def release_conn(self):
                    pass
            
            key = f"{bucket_name}/{object_name}"
            if key not in uploaded_files:
                raise Exception("Object not found")
            return MockResponse(uploaded_files[key])

    mock_client = MockMinioClient()
    monkeypatch.setattr("app.api.v1.expense.minio_client", mock_client)
    monkeypatch.setattr("app.tasks.import_task.minio_client", mock_client)
    return uploaded_files


@pytest.fixture
def client(db, mock_redis, mock_grpc_user, mock_kafka, mock_minio, monkeypatch):
    def override_get_db():
        try:
            yield db
        finally:
            pass
            
    # Standard test user ID
    test_user = CurrentUser(user_id="d3b07384-d113-4ec6-a5d9-c0c20177cf03", roles=["USER"])
    def override_current_user():
        return test_user

    class MockTask:
        id = "mock-task-id"
        state = "PENDING"

    monkeypatch.setattr("app.api.v1.expense.import_csv_task.delay", lambda *a, **kw: MockTask())

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_current_user
    
    with TestClient(app) as c:
        yield c
        
    app.dependency_overrides.clear()
