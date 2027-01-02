from datetime import datetime
from pathlib import Path

from bson import ObjectId
from bson.errors import InvalidId
from drf_spectacular.utils import extend_schema_field

SRC_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = SRC_DIR / "common" / "data"

@extend_schema_field({
    'type': 'string',
    'format': 'objectid',
    'pattern': '^[a-fA-F0-9]{24}$',
    'example': '507f1f77bcf86cd799439011',
})
class ObjectIdConverter:

    regex = '[a-fA-F0-9]{24}'

    def to_python(self, value: str) -> ObjectId:
        try:
            return ObjectId(value)
        except InvalidId:
            raise ValueError("The give value is not a valid ObjectId.")

    def to_url(self, value: ObjectId | str) -> str:
        return str(value)

def format_datetime_to_convention(dt: datetime) -> str:
    return dt.isoformat(timespec="milliseconds").replace("+00:00", "Z")