import json
import logging
from datetime import UTC, datetime

from bson import ObjectId
from django.db.models import QuerySet
from django.shortcuts import get_object_or_404
from django_mongodb_backend import transaction

from src.common.exceptions import Conflict, UnprocesableEntity
from src.common.utils import DATA_DIR, format_datetime_to_convention
from src.messaging.envelope import Envelope
from src.messaging.publisher import publish
from src.progress.models import BookInfo, Progress, ReadingSession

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

    def create(self, user_id: ObjectId, new_progress_book_info: BookInfo):

        with transaction.atomic():
            already_in_progress = Progress.objects.filter(user_id=user_id, book_info__book_id=new_progress_book_info.book_id, completed_at__isnull = True)
            
            if already_in_progress:
                raise Conflict("No puedes tener dos progresos simultáneos del mismo libro")
            
            progress = Progress.objects.create(user_id=user_id, book_info = new_progress_book_info)
        
        return progress


    def update(self, user_id: ObjectId, progress_id: ObjectId, new_page: int):
        with transaction.atomic():
            progress = get_object_or_404(Progress, pk=progress_id, user_id=user_id)

            if progress.current_page >= new_page:
                raise UnprocesableEntity(detail="La actualización del progreso debe ser a alguna página posterior")
            if progress.book_info.total_pages is not None and progress.book_info.total_pages < new_page:
                raise UnprocesableEntity(detail="La actualización del progreso debe ser menor o igual al total de páginas del libro")

            session = ReadingSession(pages_delta=new_page-progress.current_page)

            progress.current_page = new_page
            progress.read_sessions.append(session)
            if progress.current_page == progress.book_info.total_pages:
                completion_date = datetime.now(UTC)
                progress.completed_at = completion_date
                progress.last_update = completion_date
                progress.save(update_fields=["current_page", "read_sessions","last_update","completed_at"])
                transaction.on_commit(lambda: publish(Envelope(type="stats-progress.progress.completed",
                                                         data={"userId": str(user_id) ,"bookId": str(progress.book_info.book_id), 
                                                               "completedAt": format_datetime_to_convention(progress.completed_at)})))

            else: 
                progress.save(update_fields=["current_page", "read_sessions","last_update"])

        return progress            


    def delete(self, user_id: ObjectId, progress_id: ObjectId) -> bool:
        deleted, _ = Progress.objects.filter(pk=progress_id,user_id=user_id).delete()
        return deleted > 0

    def example(self, msg):
        logger.warning(msg)
