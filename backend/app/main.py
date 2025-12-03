from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1 import router as api_router
from app.core.config import settings
from app.core.exceptions import (
    http_error_handler,
    unhandled_exception_handler,
    validation_exception_handler,
)
from app.core.logging_config import setup_logging


def create_app() -> FastAPI:
    setup_logging()

    app = FastAPI(title=settings.PROJECT_NAME, version="0.1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.CORS_ORIGINS] or ["http://localhost:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Exception handlers
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)

    # FastAPI already has a default HTTPException handler, we override it to log.
    from fastapi import HTTPException  # imported here to avoid circular import

    app.add_exception_handler(HTTPException, http_error_handler)

    # Health check
    @app.get("/health", response_class=JSONResponse)
    async def health() -> dict[str, str]:  # pragma: no cover - trivial
        return {"status": "ok"}

    app.include_router(api_router, prefix=settings.API_V1_STR)

    return app


app = create_app()
