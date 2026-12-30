import json
import logging
from datetime import UTC, datetime

from src.common.utils import DATA_DIR
from src.messaging.envelope import Envelope
from src.messaging.publisher import publish

logger = logging.getLogger(__name__)

class ProgressService:

    def __init__(self):
        self.progress = None
        with open(DATA_DIR / "progress.json", mode="r", encoding="utf-8") as archivo:
            self.progress = json.load(archivo)[0]

    def example(self, msg):
        logger.warning(msg)

    def update_progress(self, currentPage: int, progress_id: str):
        progress = self.progress
        progress["currentPage"] = currentPage
        progress["completedAt"] = datetime.now(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")

        if progress["currentPage"] == progress["bookInfo"]["totalPages"]:
            publish(Envelope(type="stats-progress.progress.completed",
                             data={"userId": "example-id" ,"bookId": progress["bookInfo"]["bookId"], "completedAt": progress["completedAt"]}))

        return progress

    