import logging
import typing
import uuid

import litestar
from litestar import status_codes
from litestar.exceptions import HTTPException
from litestar.exceptions.responses import create_debug_response, create_exception_response
from sqlalchemy import exc as sa_exc


logger: typing.Final = logging.getLogger(__name__)

UNEXPECTED_ERROR_MESSAGE: typing.Final = "Что-то пошло не так, попробуйте позже."


if typing.TYPE_CHECKING:
    from advanced_alchemy.exceptions import DuplicateKeyError, ForeignKeyError, NotFoundError


def duplicate_key_error_handler(_: object, exc: DuplicateKeyError) -> litestar.Response[dict[str, typing.Any]]:
    return litestar.Response(
        media_type=litestar.MediaType.JSON,
        content={"detail": exc.detail},
        status_code=status_codes.HTTP_400_BAD_REQUEST,
    )


def not_found_error_handler(_: object, __: NotFoundError | ForeignKeyError) -> litestar.Response[dict[str, typing.Any]]:
    return litestar.Response(
        media_type=litestar.MediaType.JSON,
        content={"detail": "Not found"},
        status_code=status_codes.HTTP_404_NOT_FOUND,
    )


def database_unavailable_handler(request: litestar.Request, exc: Exception) -> litestar.Response[typing.Any]:
    if not isinstance(exc, sa_exc.TimeoutError) and not isinstance(exc.__cause__, sa_exc.TimeoutError):
        if request.app.debug:
            return create_debug_response(request=request, exc=exc)
        return unexpected_error_handler(request, exc)
    return litestar.Response(
        media_type=litestar.MediaType.JSON,
        content={"detail": "Database unavailable"},
        status_code=status_codes.HTTP_503_SERVICE_UNAVAILABLE,
    )


def unexpected_error_handler(request: litestar.Request, exc: Exception) -> litestar.Response[dict[str, str]]:
    incident_id: typing.Final = uuid.uuid4().hex[:12]
    logger.error("Unexpected error %s on %s %s", incident_id, request.method, request.url.path, exc_info=exc)
    return litestar.Response(
        media_type=litestar.MediaType.JSON,
        content={"detail": UNEXPECTED_ERROR_MESSAGE, "incident_id": incident_id},
        status_code=status_codes.HTTP_500_INTERNAL_SERVER_ERROR,
    )


def http_exception_handler(request: litestar.Request, exc: HTTPException) -> litestar.Response[typing.Any]:
    return create_exception_response(request=request, exc=exc)
