"""Сквозной тест среза: HTTP -> роутер -> служба -> репозитории SQLAlchemy -> БД."""

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from formcheck_api.adapters.db.models import AnalysisRow
from formcheck_api.adapters.db.repositories import (
    SqlAnalysisRepository,
    SqlExerciseRepository,
    SqlReferenceRepository,
)
from formcheck_api.api.dependencies import get_analysis_service
from formcheck_api.config import Settings, get_settings
from formcheck_api.main import create_app
from formcheck_api.services.analysis_service import AnalysisService
from formcheck_api.services.ports import StoredObject
from tests.data import ATHLETE_ID, GOOD_VIDEO, JWT_SECRET, OTHER_USER_ID, SQUAT, VIDEO_KEY
from tests.fakes import InMemoryVideoStorage, RecordingTaskPublisher


@pytest.fixture
def tasks():
    return RecordingTaskPublisher()


@pytest.fixture
def client(session, tasks):
    app = create_app()
    app.dependency_overrides[get_settings] = lambda: Settings("sqlite://", JWT_SECRET, "", "videos", "")
    app.dependency_overrides[get_analysis_service] = lambda: AnalysisService(
        exercises=SqlExerciseRepository(session),
        references=SqlReferenceRepository(session),
        analyses=SqlAnalysisRepository(session),
        videos=InMemoryVideoStorage({VIDEO_KEY: StoredObject(**GOOD_VIDEO)}),
        tasks=tasks,
    )
    return TestClient(app)


def auth(user_id=ATHLETE_ID) -> dict:
    token = jwt.encode({"sub": str(user_id)}, JWT_SECRET, algorithm="HS256")
    return {"Authorization": f"Bearer {token}"}


def body(**changes) -> dict:
    return {"exercise_id": SQUAT.id, "video_key": VIDEO_KEY, "duration_s": 45, "width_px": 1080, "height_px": 1920} | changes


def test_start_analysis_returns_202_and_saves_row(client, session, tasks):
    response = client.post("/api/analyses", json=body(), headers=auth())

    assert response.status_code == 202
    data = response.json()
    assert data["status"] == "queued" and data["compare_with_reference"] is True
    row = session.scalars(select(AnalysisRow)).one()
    assert str(row.id) == data["analysis_id"] and row.status == "queued"
    assert tasks.published == [row.id]


def test_foreign_video_is_forbidden(client, session):
    response = client.post("/api/analyses", json=body(), headers=auth(OTHER_USER_ID))

    assert response.status_code == 403
    assert response.json()["error"] == "access_denied"
    assert session.scalars(select(AnalysisRow)).all() == []


def test_too_long_video_returns_422_with_reason(client):
    response = client.post("/api/analyses", json=body(duration_s=150), headers=auth())

    assert response.status_code == 422
    assert response.json()["details"] == ["Видео длиннее 2 минут"]


def test_unknown_exercise_returns_404(client):
    response = client.post("/api/analyses", json=body(exercise_id=99), headers=auth())
    assert response.status_code == 404


def test_bad_token_returns_401(client):
    response = client.post("/api/analyses", json=body(), headers={"Authorization": "Bearer broken"})
    assert response.status_code == 401
