from datetime import date
from typing import ClassVar

from django.db import models
from django.db.models import Q
from django_mongodb_backend.constraints import EmbeddedFieldUniqueConstraint
from django_mongodb_backend.fields import (
    ArrayField,
    EmbeddedModelArrayField,
    EmbeddedModelField,
    ObjectIdField,
)
from django_mongodb_backend.models import EmbeddedModel

from src.progress.constraints import ActiveProgressConstraint


class BookInfo(EmbeddedModel):
    book_id = ObjectIdField()
    title = models.CharField(max_length=255)
    author = models.CharField(null=True,max_length=255)
    year = models.IntegerField(null=True)
    cover = models.URLField(null=True)
    genres = ArrayField(models.CharField(max_length=50), default=list)
    total_pages = models.PositiveIntegerField(null=True)

class ReadingSession(EmbeddedModel):
    pages_delta = models.PositiveIntegerField()
    date = models.DateField(default=date.today)

class Progress(models.Model):
    user_id = ObjectIdField(db_index=True)
    current_page = models.PositiveIntegerField(default=0)
    started_at = models.DateTimeField(auto_now_add=True)
    last_update = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null = True)
    book_info = EmbeddedModelField(BookInfo)
    read_sessions = EmbeddedModelArrayField(ReadingSession, default=list)

    class Meta:
        constraints = [
            ActiveProgressConstraint(
                fields=["user_id", "book_info.book_id"],
                condition=Q(completed_at__isnull=True),
                name="unique_active_book_progress_per_user",
            )
        ]
