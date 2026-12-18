"""Общие тестовые данные."""

from uuid import UUID

from formcheck_api.domain.analysis import Exercise

ATHLETE_ID = UUID("11111111-1111-1111-1111-111111111111")
OTHER_USER_ID = UUID("22222222-2222-2222-2222-222222222222")
JWT_SECRET = "test-secret-for-pytest-only-32-bytes!"

SQUAT = Exercise(id=1, code="squat", name="Присед")
OHP = Exercise(id=3, code="ohp", name="Жим стоя")
BENCH = Exercise(id=4, code="bench_press", name="Жим лёжа")  # Won't (FR-20), выключен
EXERCISES = [(SQUAT, True), (OHP, True), (BENCH, False)]  # (упражнение, включено ли)

VIDEO_KEY = f"videos/{ATHLETE_ID}/set-1.mp4"
GOOD_VIDEO = {"size_bytes": 80 * 1024 * 1024, "content_type": "video/mp4"}
