"""Правила проверки видео перед анализом (FR-04, A-04)."""

from dataclasses import dataclass
from typing import Protocol

MB = 1024 * 1024
ALLOWED_CONTENT_TYPES = ("video/mp4", "video/quicktime")  # MP4 и MOV
MAX_SIZE_BYTES = 300 * MB
MAX_DURATION_S = 120
MIN_SHORT_SIDE_PX = 720


@dataclass(frozen=True)
class VideoInfo:
    content_type: str
    size_bytes: int
    duration_s: float
    width_px: int
    height_px: int


class VideoRule(Protocol):
    def check(self, video: VideoInfo) -> str | None:
        """Возвращает текст проблемы или None, если видео подходит."""


class FormatRule:
    def check(self, video: VideoInfo) -> str | None:
        if video.content_type not in ALLOWED_CONTENT_TYPES:
            return "Поддерживаются только видео в формате MP4 или MOV"
        return None


class SizeRule:
    def check(self, video: VideoInfo) -> str | None:
        if video.size_bytes > MAX_SIZE_BYTES:
            return f"Размер видео больше {MAX_SIZE_BYTES // MB} МБ"
        return None


class DurationRule:
    def check(self, video: VideoInfo) -> str | None:
        if video.duration_s > MAX_DURATION_S:
            return f"Видео длиннее {MAX_DURATION_S // 60} минут"
        return None


class ResolutionRule:
    def check(self, video: VideoInfo) -> str | None:
        if min(video.width_px, video.height_px) < MIN_SHORT_SIDE_PX:
            return f"Качество видео ниже {MIN_SHORT_SIDE_PX}p"
        return None


DEFAULT_RULES: tuple[VideoRule, ...] = (FormatRule(), SizeRule(), DurationRule(), ResolutionRule())


def find_video_problems(video: VideoInfo, rules: tuple[VideoRule, ...] = DEFAULT_RULES) -> list[str]:
    problems = (rule.check(video) for rule in rules)
    return [problem for problem in problems if problem is not None]
