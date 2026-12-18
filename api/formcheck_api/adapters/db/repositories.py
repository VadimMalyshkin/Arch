"""Репозитории на SQLAlchemy. Переводят строки БД в объекты предметной области и обратно."""

from decimal import Decimal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from formcheck_api.adapters.db.models import AnalysisRow, ExerciseRow, ReferenceRow
from formcheck_api.domain.analysis import Analysis, Exercise


class SqlExerciseRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_active(self, exercise_id: int) -> Exercise | None:
        row = self._session.get(ExerciseRow, exercise_id)
        if row is None or not row.is_active:
            return None
        return Exercise(id=row.id, code=row.code, name=row.name)


class SqlReferenceRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def exists(self, user_id: UUID, exercise_id: int) -> bool:
        query = select(ReferenceRow.id).where(
            ReferenceRow.user_id == user_id, ReferenceRow.exercise_id == exercise_id
        )
        return self._session.scalar(query) is not None


class SqlAnalysisRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, analysis: Analysis) -> None:
        self._session.merge(
            AnalysisRow(
                id=analysis.id,
                user_id=analysis.user_id,
                exercise_id=analysis.exercise_id,
                video_key=analysis.video_key,
                video_duration_s=Decimal(str(analysis.video_duration_s)),
                status=analysis.status.value,
                compare_with_reference=analysis.compare_with_reference,
                created_at=analysis.created_at,
                finished_at=None,
            )
        )
        self._session.commit()
