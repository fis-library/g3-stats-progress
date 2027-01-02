from dataclasses import asdict, dataclass, field, fields
from datetime import UTC, datetime
from uuid import uuid4

from src.common.utils import format_datetime_to_convention


def generate_id() -> str:
    return str(uuid4())

def current_datetime() -> str:
    return format_datetime_to_convention(datetime.now(UTC))

@dataclass(frozen=True)
class Envelope:
    type: str
    data: dict
    id: str = field(default_factory=generate_id)
    source: str = field(default="stats-progress")
    occurredAt: str = field(default_factory=current_datetime)

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, body):
        names = {f.name for f in fields(cls)}
        missing_fields = names - body.keys()
        if missing_fields:
            raise ValueError(f"Missing fields: {', '.join(sorted(missing_fields))}")
        return cls(**{name: body[name] for name in names})