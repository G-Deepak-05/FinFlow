import os
from typing import Any, Optional
from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=True
    )

    PROJECT_NAME: str = "FinFlow Expense Service"
    API_V1_STR: str = "/api/v1"

    # PostgreSQL Configurations
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "finflow_expense"
    SQLALCHEMY_DATABASE_URI: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def assemble_db_connection(cls, data: Any) -> Any:
        if isinstance(data, dict) and not data.get("SQLALCHEMY_DATABASE_URI"):
            server = data.get("POSTGRES_SERVER", "localhost")
            user = data.get("POSTGRES_USER", "postgres")
            password = data.get("POSTGRES_PASSWORD", "postgres")
            db = data.get("POSTGRES_DB", "finflow_expense")
            data["SQLALCHEMY_DATABASE_URI"] = f"postgresql://{user}:{password}@{server}/{db}"
        return data

    # Redis Configurations
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_URL: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def assemble_redis_connection(cls, data: Any) -> Any:
        if isinstance(data, dict):
            port = data.get("REDIS_PORT")
            if isinstance(port, str) and port.startswith("tcp://"):
                try:
                    data["REDIS_PORT"] = int(port.split(":")[-1])
                except (ValueError, IndexError):
                    data["REDIS_PORT"] = 6379
            
            if not data.get("REDIS_URL"):
                host = data.get("REDIS_HOST", "localhost")
                r_port = data.get("REDIS_PORT", 6379)
                data["REDIS_URL"] = f"redis://{host}:{r_port}/0"
        return data

    # Kafka Configurations
    KAFKA_BOOTSTRAP_SERVERS: str = "localhost:9092"
    KAFKA_TOPIC_TRANSACTION_CREATED: str = "finflow.expense.transaction.created"
    KAFKA_TOPIC_TRANSACTION_UPDATED: str = "finflow.expense.transaction.updated"

    # MinIO Configurations
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_SECURE: bool = False
    MINIO_BUCKET_NAME: str = "finflow-csv-imports"

    # Auth gRPC Configurations
    AUTH_GRPC_SERVER: str = "localhost:50051"


settings = Settings()
