from rest_framework import status
from rest_framework.exceptions import APIException, NotFound, ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

from incidents.domain.exceptions import ConcurrentStatusChange, IncidentNotFound, InvalidTransition


class StatusConflict(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = "Инцидент изменился. Обновите список."
    default_code = "status_conflict"


def _transition_message(error: InvalidTransition) -> str:
    allowed = error.allowed
    if allowed is None:
        return "Инцидент уже решён."
    return (
        f"Из статуса «{error.current.label}» можно перейти "
        f"только в «{allowed.label}» ({allowed.value})."
    )


def exception_handler(exc: Exception, context: dict) -> Response | None:
    if isinstance(exc, IncidentNotFound):
        exc = NotFound("Инцидент не найден.")
    elif isinstance(exc, InvalidTransition):
        exc = ValidationError({"status": [_transition_message(error=exc)]})
    elif isinstance(exc, ConcurrentStatusChange):
        exc = StatusConflict()

    return drf_exception_handler(exc, context)
