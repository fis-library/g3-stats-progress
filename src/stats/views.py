import json

from drf_spectacular.utils import extend_schema
from rest_framework.request import Request
from rest_framework.views import APIView, Response

from src.common.utils import DATA_DIR
from src.stats.serializers import StatsFilterSerializer

#TODO Autentication and logic

class StatsView(APIView):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.stat = None
        with open(DATA_DIR / "stats.json", mode="r", encoding="utf-8") as archivo:
            self.stat = json.load(archivo)

    @extend_schema(parameters=[StatsFilterSerializer])
    def get(self, request: Request):
        query_param_validator = StatsFilterSerializer(data=request.query_params)
        query_param_validator.is_valid(raise_exception=True)
        period = query_param_validator.validated_data["period"]
        return Response(self.stat[period])




