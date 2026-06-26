import os
from typing import Any, Dict, Optional
from pydantic import PostgresDsn, RedisDsn, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=True
    )

    PROJECT_NAME: str = "FinFlow Search Service"
    API_V1_STR: str = "/api/v1"
    ELASTICSEARCH_URL: str = "http://localhost:9200"

    # PostgreSQL Configurations
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "finflow_search"
    SQLALCHEMY_DATABASE_URI: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def assemble_db_connection(cls, data: Any) -> Any:
        if isinstance(data, dict) and not data.get("SQLALCHEMY_DATABASE_URI"):
            server = data.get("POSTGRES_SERVER", "localhost")
            user = data.get("POSTGRES_USER", "postgres")
            password = data.get("POSTGRES_PASSWORD", "postgres")
            db = data.get("POSTGRES_DB", "finflow_search")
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

    # JWT configurations
    # In docker / k8s environment we will place certificates in a certs directory
    JWT_PRIVATE_KEY_PATH: str = "certs/private_key.pem"
    JWT_PUBLIC_KEY_PATH: str = "certs/public_key.pem"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    COOKIE_SECURE: bool = False


settings = Settings()
