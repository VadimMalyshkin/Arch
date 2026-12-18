"""Порты, через которые служба анализа работает с внешним миром.

Каждый порт содержит только то, что нужно службе. Реализации лежат в adapters.
"""

from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

from formcheck_api.domain.analysis import Analysis, Exercise


@dataclass(frozen=True)
class StoredObject:
    size_bytes: int
    content_type: str


class PublishError(Exception):
    """Задачу не удалось отправить в очередь."""


class ExerciseReader(Protocol):
    def get_active(self, exercise_id: int) -> Exercise | None:
        """Упражнение из каталога или None, если его нет или оно выключено."""


class ReferenceReader(Protocol):
    def exists(self, user_id: UUID, exercise_id: int) -> bool: ...


class AnalysisWriter(Protocol):
    def save(self, analysis: Analysis) -> None: ...


class VideoMetadataReader(Protocol):
    def stat(self, key: str) -> StoredObject | None:
        """Размер и тип загруженного файла или None, если файла нет."""


class AnalysisTaskPublisher(Protocol):
    def publish_analysis(self, analysis_id: UUID) -> None:
        """Ставит анализ в очередь, при сбое выбрасывает PublishError."""
