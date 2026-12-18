from datetime import datetime, timezone

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from formcheck_api.adapters.db.models import Base, ExerciseRow, ReferenceRow, UserRow
from tests.data import ATHLETE_ID, EXERCISES, OTHER_USER_ID, SQUAT


@pytest.fixture
def session():
    """SQLite в памяти с той же схемой, что и в PostgreSQL."""
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    now = datetime.now(timezone.utc)
    with Session(engine) as session:
        for user_id, email in ((ATHLETE_ID, "athlete@example.com"), (OTHER_USER_ID, "other@example.com")):
            session.add(UserRow(id=user_id, email=email, role="athlete", pd_consent_at=now, created_at=now))
        for exercise, active in EXERCISES:
            session.add(ExerciseRow(id=exercise.id, code=exercise.code, name=exercise.name, config={}, is_active=active))
        session.flush()
        session.add(ReferenceRow(user_id=ATHLETE_ID, exercise_id=SQUAT.id, video_key="refs/squat.mp4", created_at=now))
        session.commit()
        yield session
