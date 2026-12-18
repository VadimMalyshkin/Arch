"""Реализации портов в памяти для тестов службы."""

from uuid import UUID

from formcheck_api.domain.analysis import Analysis, Exercise
from formcheck_api.services.ports import PublishError, StoredObject


class InMemoryExerciseRepository:
    def __init__(self, exercises: list[tuple[Exercise, bool]]) -> None:
        self._rows = {exercise.id: (exercise, active) for exercise, active in exercises}

    def get_active(self, exercise_id: int) -> Exercise | None:
        exercise, active = self._rows.get(exercise_id, (None, False))
        return exercise if active else None


class InMemoryReferenceRepository:
    def __init__(self, pairs: set[tuple[UUID, int]] | None = None) -> None:
        self._pairs = pairs or set()

    def exists(self, user_id: UUID, exercise_id: int) -> bool:
        return (user_id, exercise_id) in self._pairs


class InMemoryAnalysisRepository:
    def __init__(self) -> None:
        self.saved: dict[UUID, Analysis] = {}

    def save(self, analysis: Analysis) -> None:
        self.saved[analysis.id] = analysis


class InMemoryVideoStorage:
    def __init__(self, objects: dict[str, StoredObject] | None = None) -> None:
        self._objects = objects or {}

    def stat(self, key: str) -> StoredObject | None:
        return self._objects.get(key)


class RecordingTaskPublisher:
    def __init__(self, broken: bool = False) -> None:
        self.published: list[UUID] = []
        self._broken = broken

    def publish_analysis(self, analysis_id: UUID) -> None:
        if self._broken:
            raise PublishError("RabbitMQ недоступен")
        self.published.append(analysis_id)
