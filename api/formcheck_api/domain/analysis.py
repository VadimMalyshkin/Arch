"""Сущности предметной области, которые нужны для запуска анализа."""

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import StrEnum
from uuid import UUID, uuid4


class AnalysisStatus(StrEnum):
    QUEUED = "queued"
    PROCESSING = "processing"
    DONE = "done"
    FAILED = "failed"


@dataclass(frozen=True)
class Exercise:
    id: int
    code: str
    name: str


@dataclass
class Analysis:
    id: UUID
    user_id: UUID
    exercise_id: int
    video_key: str
    video_duration_s: float
    compare_with_reference: bool
    status: AnalysisStatus
    created_at: datetime

    @classmethod
    def queued(
        cls,
        user_id: UUID,
        exercise_id: int,
        video_key: str,
        video_duration_s: float,
        compare_with_reference: bool,
    ) -> "Analysis":
        return cls(
            id=uuid4(),
            user_id=user_id,
            exercise_id=exercise_id,
            video_key=video_key,
            video_duration_s=video_duration_s,
            compare_with_reference=compare_with_reference,
            status=AnalysisStatus.QUEUED,
            created_at=datetime.now(timezone.utc),
        )

    def fail(self) -> None:
        self.status = AnalysisStatus.FAILED
