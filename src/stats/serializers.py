from rest_framework.serializers import ChoiceField, Serializer


class StatsFilterSerializer(Serializer):

    period = ChoiceField(choices=["general", "month", "year"], default="general")