"""Публикация задач на анализ в RabbitMQ через Celery."""

from uuid import UUID

from celery import Celery
from kombu.exceptions import OperationalError

from formcheck_api.services.ports import PublishError

ANALYZE_TASK = "formcheck.worker.analyze_video"
ANALYSIS_QUEUE = "analysis"


class CeleryTaskPublisher:
    def __init__(self, celery_app: Celery) -> None:
        self._celery = celery_app

    def publish_analysis(self, analysis_id: UUID) -> None:
        try:
            self._celery.send_task(ANALYZE_TASK, args=[str(analysis_id)], queue=ANALYSIS_QUEUE)
        except OperationalError as exc:
            raise PublishError(str(exc)) from exc
