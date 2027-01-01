from rest_framework.exceptions import APIException
from rest_framework.status import HTTP_422_UNPROCESSABLE_ENTITY


class UnprocesableEntity(APIException):
    status_code = HTTP_422_UNPROCESSABLE_ENTITY
    default_detail = "The entity has invalid values"
    default_code = "UNPROCESABLE_ENTITY"