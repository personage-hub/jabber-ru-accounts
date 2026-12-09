"""Ошибки: пользователь всегда получает понятный JSON, а не голый 50x."""

import logging
import uuid
from typing import Any

from litestar import MediaType, Request, Response
from litestar.exceptions import HTTPException
from litestar.status_codes import HTTP_500_INTERNAL_SERVER_ERROR

logger = logging.getLogger(__name__)

GENERIC_MESSAGE = "Что-то пошло не так, попробуйте позже."


def http_exception_handler(
    _: Request[Any, Any, Any], exc: HTTPException
) -> Response[dict[str, object]]:
    return Response(
        content={"ok": False, "error": exc.detail, "status": exc.status_code},
        status_code=exc.status_code,
        media_type=MediaType.JSON,
    )


def unhandled_exception_handler(
    request: Request[Any, Any, Any], exc: Exception
) -> Response[dict[str, object]]:
    # Номер инцидента попадает и в лог, и в ответ: по нему легко найти стектрейс.
    incident_id = uuid.uuid4().hex[:12]
    logger.exception("Unhandled error %s on %s %s", incident_id, request.method, request.url.path)
    return Response(
        content={"ok": False, "error": GENERIC_MESSAGE, "incident_id": incident_id},
        status_code=HTTP_500_INTERNAL_SERVER_ERROR,
        media_type=MediaType.JSON,
    )
