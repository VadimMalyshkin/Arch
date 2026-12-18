"""Настройки берутся из переменных окружения."""

import os
from dataclasses import dataclass
from functools import lru_cache


@dataclass(frozen=True)
class Settings:
    database_url: str
    jwt_secret: str
    s3_endpoint: str
    s3_bucket: str
    broker_url: str


@lru_cache
def get_settings() -> Settings:
    return Settings(
        database_url=os.environ.get("FORMCHECK_DATABASE_URL", "postgresql+psycopg://formcheck@localhost/formcheck"),
        jwt_secret=os.environ["FORMCHECK_JWT_SECRET"],
        s3_endpoint=os.environ.get("FORMCHECK_S3_ENDPOINT", "http://localhost:8333"),
        s3_bucket=os.environ.get("FORMCHECK_S3_BUCKET", "videos"),
        broker_url=os.environ.get("FORMCHECK_BROKER_URL", "amqp://guest:guest@localhost:5672//"),
    )
