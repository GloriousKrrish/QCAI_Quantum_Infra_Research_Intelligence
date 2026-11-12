"""
Quantum Estate X — Standardized API Exception Handlers.

Registers global exception handlers on the FastAPI application instance:
- Validation errors (HTTP 422) with field-level details
- Entity not found (HTTP 404) with entity type and identifier
- Conflict / duplicate (HTTP 409) with conflicting field
- Business logic violation (HTTP 400) with actionable message
- Database lock timeout (HTTP 503) with retry suggestion
- Internal server errors (HTTP 500) with error tracking ID, no stack trace leaked
"""

from __future__ import annotations

from datetime import datetime, timezone
import logging
import uuid
from typing import Any, Dict, Optional

from fastapi import FastAPI, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from backend.app.core.database import (
    BusinessRuleViolationError,
    DatabaseError,
    DatabaseLockTimeoutError,
    EntityConflictError,
    EntityNotFoundError,
)

logger = logging.getLogger("quantum_estate_x.errors")


def build_error_envelope(
    code: str,
    message: str,
    details: Optional[Any] = None,
    tracking_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Generates the standardized platform error JSON envelope."""
    return {
        "success": False,
        "error": {
            "code": code,
            "message": message,
            "details": details,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "tracking_id": tracking_id or f"err-{uuid.uuid4().hex[:12]}",
        },
    }


def register_exception_handlers(app: FastAPI) -> None:
    """Attaches unified exception handlers to the FastAPI application instance."""

    @app.exception_handler(RequestValidationError)
    async def request_validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        errors = []
        for err in exc.errors():
            loc = " -> ".join(str(x) for x in err.get("loc", []))
            errors.append({
                "field": loc,
                "message": err.get("msg", "Invalid input"),
                "type": err.get("type", "value_error"),
            })

        envelope = build_error_envelope(
            code="VALIDATION_ERROR",
            message=f"Request validation failed on {len(errors)} field(s).",
            details=errors,
        )
        envelope["detail"] = jsonable_encoder(exc.errors())
        return JSONResponse(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, content=envelope)

    @app.exception_handler(ValidationError)
    async def pydantic_validation_exception_handler(
        request: Request, exc: ValidationError
    ) -> JSONResponse:
        errors = []
        for err in exc.errors():
            loc = " -> ".join(str(x) for x in err.get("loc", []))
            errors.append({
                "field": loc,
                "message": err.get("msg", "Invalid value"),
                "type": err.get("type", "value_error"),
            })

        envelope = build_error_envelope(
            code="SCHEMA_VALIDATION_ERROR",
            message=f"Schema validation failed on {len(errors)} field(s).",
            details=errors,
        )
        envelope["detail"] = jsonable_encoder(exc.errors())
        return JSONResponse(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, content=envelope)

    @app.exception_handler(EntityNotFoundError)
    async def entity_not_found_handler(
        request: Request, exc: EntityNotFoundError
    ) -> JSONResponse:
        envelope = build_error_envelope(
            code="ENTITY_NOT_FOUND",
            message=exc.message,
            details=exc.details,
        )
        envelope["detail"] = exc.message
        return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content=envelope)

    @app.exception_handler(EntityConflictError)
    async def entity_conflict_handler(
        request: Request, exc: EntityConflictError
    ) -> JSONResponse:
        envelope = build_error_envelope(
            code="ENTITY_CONFLICT",
            message=exc.message,
            details=exc.details,
        )
        envelope["detail"] = exc.message
        return JSONResponse(status_code=status.HTTP_409_CONFLICT, content=envelope)

    @app.exception_handler(BusinessRuleViolationError)
    async def business_rule_handler(
        request: Request, exc: BusinessRuleViolationError
    ) -> JSONResponse:
        envelope = build_error_envelope(
            code=getattr(exc, "code", "BUSINESS_RULE_VIOLATION"),
            message=exc.message,
            details=exc.details,
        )
        envelope["detail"] = exc.message
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content=envelope)

    @app.exception_handler(DatabaseLockTimeoutError)
    async def database_lock_handler(
        request: Request, exc: DatabaseLockTimeoutError
    ) -> JSONResponse:
        envelope = build_error_envelope(
            code="DATABASE_LOCK_TIMEOUT",
            message="Database is temporarily busy under high concurrent load. Please retry the request.",
            details={"retryable": True, "retry_after_seconds": 1.0},
        )
        envelope["detail"] = "Database is temporarily busy. Please retry."
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content=envelope,
            headers={"Retry-After": "1"},
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(
        request: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        envelope = build_error_envelope(
            code=f"HTTP_{exc.status_code}",
            message=str(exc.detail),
            details={"status_code": exc.status_code},
        )
        envelope["detail"] = exc.detail
        return JSONResponse(
            status_code=exc.status_code,
            content=envelope,
            headers=getattr(exc, "headers", None),
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        tracking_id = f"err-{uuid.uuid4().hex[:12]}"
        logger.error(
            f"Unhandled server exception [{tracking_id}] on {request.method} {request.url.path}: {exc}",
            exc_info=True,
        )
        envelope = build_error_envelope(
            code="INTERNAL_SERVER_ERROR",
            message="An unexpected server error occurred. Our engineering telemetry has logged this event.",
            details={"tracking_id": tracking_id},
            tracking_id=tracking_id,
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=envelope,
        )
