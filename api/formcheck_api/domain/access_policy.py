"""Правила доступа к данным (NFR-03). В срезе UC-04 нужна только проверка владельца видео."""

from uuid import UUID

from formcheck_api.errors import AccessDenied


def user_video_prefix(user_id: UUID) -> str:
    return f"videos/{user_id}/"


def ensure_video_owner(user_id: UUID, video_key: str) -> None:
    if not video_key.startswith(user_video_prefix(user_id)) or ".." in video_key:
        raise AccessDenied("Это видео загружено другим пользователем")
