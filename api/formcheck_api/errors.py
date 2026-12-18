"""Ошибки приложения. Каждая ошибка знает свой код, а HTTP-статус выбирается в api/errors.py."""


class FormCheckError(Exception):
    code = "error"

    def __init__(self, message: str, details: list[str] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or []


class AccessDenied(FormCheckError):
    code = "access_denied"


class NotFound(FormCheckError):
    code = "not_found"


class InvalidVideo(FormCheckError):
    code = "invalid_video"


class QueueUnavailable(FormCheckError):
    code = "queue_unavailable"
