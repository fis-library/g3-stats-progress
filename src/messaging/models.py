from django.db import models


class ProcessedMessage(models.Model):
    message_id = models.UUIDField(unique=True)