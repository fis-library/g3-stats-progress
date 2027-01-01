from rest_framework.exceptions import APIException
from rest_framework.status import HTTP_409_CONFLICT, HTTP_422_UNPROCESSABLE_ENTITY


class UnprocesableEntity(APIException):
    status_code = HTTP_422_UNPROCESSABLE_ENTITY
    default_detail = "The entity has invalid values"
    default_code = "UNPROCESABLE_ENTITY"

class Conflict(APIException):
    status_code = HTTP_409_CONFLICT
    default_detail = "The operation has a conflict in the database"
    default_code = "CONFLICT"