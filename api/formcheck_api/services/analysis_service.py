"""Служба анализа: сценарий UC-04 «Проанализировать подход» (FR-04, FR-05, FR-10)."""

from dataclasses import dataclass
from uuid import UUID

from formcheck_api.domain.analysis import Analysis
from formcheck_api.domain.video_rules import DEFAULT_RULES, VideoInfo, VideoRule, find_video_problems
from formcheck_api.errors import InvalidVideo, NotFound, QueueUnavailable
from formcheck_api.services.ports import (
    AnalysisTaskPublisher,
    AnalysisWriter,
    ExerciseReader,
    PublishError,
    ReferenceReader,
    VideoMetadataReader,
)


@dataclass(frozen=True)
class StartAnalysisCommand:
    user_id: UUID
    exercise_id: int
    video_key: str
    duration_s: float
    width_px: int
    height_px: int


class AnalysisService:
    def __init__(
        self,
        exercises: ExerciseReader,
        references: ReferenceReader,
        analyses: AnalysisWriter,
        videos: VideoMetadataReader,
        tasks: AnalysisTaskPublisher,
        rules: tuple[VideoRule, ...] = DEFAULT_RULES,
    ) -> None:
        self._exercises = exercises
        self._references = references
        self._analyses = analyses
        self._videos = videos
        self._tasks = tasks
        self._rules = rules

    def start_analysis(self, cmd: StartAnalysisCommand) -> Analysis:
        exercise = self._exercises.get_active(cmd.exercise_id)
        if exercise is None:
            raise NotFound("Упражнение не найдено в каталоге")

        stored = self._videos.stat(cmd.video_key)
        if stored is None:
            raise NotFound("Видео не найдено в хранилище, загрузите его ещё раз")

        video = VideoInfo(stored.content_type, stored.size_bytes, cmd.duration_s, cmd.width_px, cmd.height_px)
        problems = find_video_problems(video, self._rules)
        if problems:
            raise InvalidVideo("Видео не прошло проверку", problems)

        analysis = Analysis.queued(
            user_id=cmd.user_id,
            exercise_id=exercise.id,
            video_key=cmd.video_key,
            video_duration_s=cmd.duration_s,
            compare_with_reference=self._references.exists(cmd.user_id, exercise.id),
        )
        self._analyses.save(analysis)

        try:
            self._tasks.publish_analysis(analysis.id)
        except PublishError as exc:
            analysis.fail()
            self._analyses.save(analysis)
            raise QueueUnavailable("Очередь анализа недоступна, попробуйте позже") from exc
        return analysis
