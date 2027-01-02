# progress/constraints.py
from django.db import DEFAULT_DB_ALIAS
from django_mongodb_backend.constraints import EmbeddedFieldUniqueConstraint

from src.common.exceptions import Conflict


class ActiveProgressConstraint(EmbeddedFieldUniqueConstraint):
    """completed_at = null."""

    def _get_condition_mql(self, model, schema_editor):
        return {"completed_at": {"$type": "null"}}

    def validate(self, model, instance, exclude=None, using=DEFAULT_DB_ALIAS):
        if instance.completed_at is not None or instance.book_info is None:
            return

        duplicados = model._default_manager.using(using).filter(
            user_id=instance.user_id,
            book_info__book_id=instance.book_info.book_id,
            completed_at__isnull=True,
        )
        if instance.pk is not None:
            duplicados = duplicados.exclude(pk=instance.pk)

        if duplicados.exists():
            raise Conflict(
                "No puedes tener dos progresos simultáneos del mismo libro",
            )