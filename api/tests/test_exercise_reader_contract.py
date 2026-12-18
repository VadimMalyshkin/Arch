"""Обе реализации ExerciseReader должны вести себя одинаково (LSP)."""

import pytest

from formcheck_api.adapters.db.repositories import SqlExerciseRepository
from tests.data import BENCH, EXERCISES, SQUAT
from tests.fakes import InMemoryExerciseRepository


@pytest.fixture(params=["memory", "sql"])
def exercises(request, session):
    if request.param == "memory":
        return InMemoryExerciseRepository(EXERCISES)
    return SqlExerciseRepository(session)


def test_returns_active_exercise(exercises):
    assert exercises.get_active(SQUAT.id) == SQUAT


def test_disabled_exercise_is_none(exercises):
    assert exercises.get_active(BENCH.id) is None


def test_missing_exercise_is_none(exercises):
    assert exercises.get_active(999) is None
