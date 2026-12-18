"""Сборка зависимостей: здесь выбираются конкретные реализации портов службы."""

from collections.abc import Iterator
from functools import lru_cache

import boto3
from celery import Celery
from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from formcheck_api.adapters.db.repositories import (
    SqlAnalysisRepository,
    SqlExerciseRepository,
    SqlReferenceRepository,
)
from formcheck_api.adapters.storage import S3VideoStorage
from formcheck_api.adapters.task_publisher import CeleryTaskPublisher
from formcheck_api.config import Settings, get_settings
from formcheck_api.services.analysis_service import AnalysisService


@lru_cache
def _session_factory(database_url: str) -> sessionmaker[Session]:
    return sessionmaker(create_engine(database_url))


@lru_cache
def _s3_client(endpoint: str):
    return boto3.client("s3", endpoint_url=endpoint)


@lru_cache
def _celery(broker_url: str) -> Celery:
    return Celery("formcheck-api", broker=broker_url)


def get_session(settings: Settings = Depends(get_settings)) -> Iterator[Session]:
    with _session_factory(settings.database_url)() as session:
        yield session


def get_analysis_service(
    session: Session = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> AnalysisService:
    return AnalysisService(
        exercises=SqlExerciseRepository(session),
        references=SqlReferenceRepository(session),
        analyses=SqlAnalysisRepository(session),
        videos=S3VideoStorage(_s3_client(settings.s3_endpoint), settings.s3_bucket),
        tasks=CeleryTaskPublisher(_celery(settings.broker_url)),
    )
