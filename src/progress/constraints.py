# progress/constraints.py
from django_mongodb_backend.constraints import EmbeddedFieldUniqueConstraint


class ActiveProgressConstraint(EmbeddedFieldUniqueConstraint):
    """completed_at = null."""

    def _get_condition_mql(self, model, schema_editor):
        return {"completed_at": {"$type": "null"}}