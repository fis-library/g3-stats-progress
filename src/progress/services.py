import json
import logging
from datetime import UTC, datetime

from bson import ObjectId
from django.db.models import QuerySet
from django.shortcuts import get_object_or_404
from django_mongodb_backend import transaction

from src.common.exceptions import Conflict, UnprocesableEntity
from src.common.utils import DATA_DIR
from src.messaging.envelope import Envelope
from src.messaging.publisher import publish
from src.progress.dtos import CreateProgressDTO
from src.progress.models import Progress

logger = logging.getLogger(__name__)

class ProgressService:

    def __init__(self):
        self.progress = None
        with open(DATA_DIR / "progress.json", mode="r", encoding="utf-8") as archivo:
            self.progress = json.load(archivo)[0]

    def get_user_progress(self, user_id: ObjectId) -> QuerySet[Progress]:

        return Progress.objects.filter(user_id=user_id)

    def get_by_id(self, user_id, progress_id):

        progress: Progress = get_object_or_404(Progress,pk=progress_id, user_id=user_id)

        return progress

    def create(self, user_id: ObjectId, new_progress: CreateProgressDTO):

        with transaction.atomic():
            already_in_progress = Progress.objects.filter(user_id=user_id, book_info__book_id=new_progress.book_info.book_id, completed_at__isnull = True)
            
            if already_in_progress:
                raise Conflict("No puedes tener dos progresos simultáneos del mismo libro")
            
            progress = Progress.objects.create(user_id=user_id, book_info = new_progress.book_info)
        
        return progress


    def update_progress(self, user_id: ObjectId, progress_id: ObjectId, new_page: int):
        with transaction.atomic():
            progress = get_object_or_404(Progress, pk=progress_id, user_id=user_id)

            if progress.current_page >= new_page:
                raise UnprocesableEntity(detail="La actualización del progreso debe ser a alguna página posterior")
            if progress.book_info.total_pages < new_page:
                raise UnprocesableEntity(detail="La actualización del progreso debe ser menor o igual al total de páginas del libro")

            progress.current_page = new_page
            progress.full_clean()

            if progress.current_page == progress.book_info.total_pages:
                progress.completed_at = datetime.now(UTC)
                progress.save(update_fields=["current_page", "completed_at"])
                transaction.on_commit(lambda: publish(Envelope(type="stats-progress.progress.completed",
                                                         data={"userId": user_id ,"bookId": progress.book_info.book_id, "completedAt": progress.completed_at})))

            else: 
                progress.save(update_fields=["current_page"])

        return progress            


    def delete(self, user_id: ObjectId, progress_id: ObjectId) -> bool:
        deleted, _ = Progress.objects.filter(pk=progress_id,user_id=user_id).delete()
        return deleted > 0

    def example(self, msg):
        logger.warning(msg)

    def update_progress_example(self, currentPage: int, progress_id: ObjectId):
        progress = self.progress
        progress["currentPage"] = currentPage
        progress["completedAt"] = datetime.now(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")

        if progress["currentPage"] == progress["bookInfo"]["totalPages"]:
            publish(Envelope(type="stats-progress.progress.completed",
                             data={"userId": "example-id" ,"bookId": progress["bookInfo"]["bookId"], "completedAt": progress["completedAt"]}))

        return progress

    