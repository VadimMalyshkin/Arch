"""Одна обработка ошибок для всех роутеров: ошибка приложения превращается в HTTP-ответ."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from formcheck_api.errors import AccessDenied, FormCheckError, InvalidVideo, NotFound, QueueUnavailable

HTTP_STATUS = {AccessDenied: 403, NotFound: 404, InvalidVideo: 422, QueueUnavailable: 503}


async def handle_formcheck_error(request: Request, exc: FormCheckError) -> JSONResponse:
    return JSONResponse(
        status_code=HTTP_STATUS.get(type(exc), 400),
        content={"error": exc.code, "message": exc.message, "details": exc.details},
    )


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(FormCheckError, handle_formcheck_error)
