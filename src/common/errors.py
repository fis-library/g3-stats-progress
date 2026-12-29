"""Formato de error común de bUkS: {code, message, details?} (conventions.md, punto 3)."""

from rest_framework import exceptions
from rest_framework.views import exception_handler as drf_exception_handler

CODES = {
    400: "VALIDATION_ERROR",
    401: "UNAUTHORIZED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
}


def exception_handler(exc, context):
    response = drf_exception_handler(exc, context)
    if response is None:
        return None

    body = {"code": CODES.get(response.status_code, "ERROR")}
    if isinstance(exc, exceptions.ValidationError):
        body["message"] = "Los datos enviados no son válidos."
        body["details"] = exc.detail
    else:
        body["message"] = str(getattr(exc, "detail", "No encontrado."))
    response.data = body
    return response
