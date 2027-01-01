from datetime import date

from django.db import models
from django_mongodb_backend.fields import (
    ArrayField,
    EmbeddedModelArrayField,
    EmbeddedModelField,
    ObjectIdField,
)
from django_mongodb_backend.models import EmbeddedModel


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

