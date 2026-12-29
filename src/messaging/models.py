from django.db import models


class ProcessedMessage(models.Model):
    message_id = models.CharField(unique=True, max_length=36)