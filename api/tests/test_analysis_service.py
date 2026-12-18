import pytest

from formcheck_api.domain.analysis import AnalysisStatus
from formcheck_api.errors import InvalidVideo, NotFound, QueueUnavailable
from formcheck_api.services.analysis_service import AnalysisService, StartAnalysisCommand
from formcheck_api.services.ports import StoredObject
from tests.data import ATHLETE_ID, BENCH, EXERCISES, GOOD_VIDEO, OHP, SQUAT, VIDEO_KEY
from tests.fakes import (
    InMemoryAnalysisRepository,
    InMemoryExerciseRepository,
    InMemoryReferenceRepository,
    InMemoryVideoStorage,
    RecordingTaskPublisher,
)


def make_service(video: StoredObject | None = StoredObject(**GOOD_VIDEO), broken_queue: bool = False):
    analyses = InMemoryAnalysisRepository()
    tasks = RecordingTaskPublisher(broken=broken_queue)
    service = AnalysisService(
        exercises=InMemoryExerciseRepository(EXERCISES),
        references=InMemoryReferenceRepository({(ATHLETE_ID, SQUAT.id)}),
        analyses=analyses,
        videos=InMemoryVideoStorage({VIDEO_KEY: video} if video else {}),
        tasks=tasks,
    )
    return service, analyses, tasks


def command(exercise_id: int = SQUAT.id, duration_s: float = 45.0) -> StartAnalysisCommand:
    return StartAnalysisCommand(ATHLETE_ID, exercise_id, VIDEO_KEY, duration_s, width_px=1080, height_px=1920)


def test_analysis_is_saved_and_queued():
    service, analyses, tasks = make_service()

    analysis = service.start_analysis(command())

    assert analysis.status is AnalysisStatus.QUEUED
    assert analysis.compare_with_reference is True  # у спортсмена есть эталон приседа (FR-10)
    assert analyses.saved == {analysis.id: analysis}
    assert tasks.published == [analysis.id]


def test_without_reference_comparison_is_off():
    service, _, _ = make_service()
    assert service.start_analysis(command(exercise_id=OHP.id)).compare_with_reference is False


@pytest.mark.parametrize("exercise_id", [BENCH.id, 99])
def test_unknown_or_disabled_exercise(exercise_id):
    service, analyses, tasks = make_service()
    with pytest.raises(NotFound):
        service.start_analysis(command(exercise_id=exercise_id))
    assert analyses.saved == {} and tasks.published == []


def test_video_missing_in_storage():
    service, _, _ = make_service(video=None)
    with pytest.raises(NotFound):
        service.start_analysis(command())


def test_invalid_video_is_not_saved():
    service, analyses, tasks = make_service()
    with pytest.raises(InvalidVideo) as error:
        service.start_analysis(command(duration_s=150))
    assert error.value.details == ["Видео длиннее 2 минут"]
    assert analyses.saved == {} and tasks.published == []


def test_queue_failure_marks_analysis_failed():
    service, analyses, _ = make_service(broken_queue=True)
    with pytest.raises(QueueUnavailable):
        service.start_analysis(command())
    [analysis] = analyses.saved.values()
    assert analysis.status is AnalysisStatus.FAILED
