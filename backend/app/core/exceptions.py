import logging
from typing import Any, Dict

from fastapi import HTTPException, Request
from fastapi.exception_handlers import http_exception_handler, request_validation_exception_handler
from fastapi.responses import JSONResponse
from pydantic import ValidationError


logger = logging.getLogger("app.exceptions")


async def http_error_handler(request: Request, exc: HTTPException) -> JSONResponse:
    logger.warning("HTTPException", extra={"path": request.url.path, "status_code": exc.status_code, "detail": exc.detail})
    return await http_exception_handler(request, exc)


async def validation_exception_handler(request: Request, exc: ValidationError) -> JSONResponse:
    logger.warning("ValidationError", extra={"path": request.url.path, "errors": exc.errors()})
    return await request_validation_exception_handler(request, exc)


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.error("Unhandled exception", exc_info=exc, extra={"path": request.url.path})
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )
