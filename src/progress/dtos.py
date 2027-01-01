from dataclasses import dataclass

from src.progress.models import BookInfo


@dataclass(frozen=True)
class CreateProgressDTO:
    book_info: BookInfo