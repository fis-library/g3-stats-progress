"""Formato de error común de bUkS: {code, message, details?} (conventions.md, punto 3)."""

from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import exceptions, serializers
from rest_framework.views import exception_handler as drf_exception_handler

CODES = {
    400: "VALIDATION_ERROR",
    401: "UNAUTHORIZED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
    409: "CONFLICT",
    422: "UNPROCESABLE_ENTITY",
    429: "TOO_MANY_REQUESTS",
}


def exception_handler(exc, context):

    if isinstance(exc, DjangoValidationError):
        exc = exceptions.ValidationError(serializers.as_serializer_error(exc))

    response = drf_exception_handler(exc, context)
    if response is None:
        return None

    body = {"code": CODES.get(response.status_code, "ERROR")}
    if isinstance(exc, exceptions.ValidationError):
        body["message"] = "Los datos enviados no son válidos."
        body["details"] = exc.detail
    elif isinstance(response.data, dict) and "detail" in response.data:
        body["message"] = str(response.data["detail"])
    else:
        body["message"] = "Error en la solicitud."
        body["details"] = response.data
    response.data = body
    return response