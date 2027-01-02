
from django_mongodb_extensions.rest_framework import (
    EmbeddedModelSerializer,
    MongoModelSerializer,
)
from rest_framework import serializers

from src.progress.models import BookInfo, Progress


class BookInfoSerializer(EmbeddedModelSerializer):
    class Meta:
        model = BookInfo
        fields = "__all__"

    def validate_total_pages(self, value: int | None) -> int | None:
        if value is not None and value <= 0:
            raise serializers.ValidationError("El libro debe tener al menos 1 página o ser desconocidas.")
        return value

class ProgressSerializer(MongoModelSerializer):

    book_info = BookInfoSerializer()

    class Meta:
        model = Progress
        exclude = ["read_sessions"]
        read_only_fields = ["id",  "user_id", "started_at", "last_update", "completed_at"]

class UpdateProgressSerializer(serializers.Serializer):
    current_page = serializers.IntegerField(min_value=1)

class CreateProgressSerializer(serializers.Serializer):
    book_info = BookInfoSerializer()