from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from src.common.serializers import HealthResponseSerializer


class HealthView(APIView):
    # Docker y el gateway la consultan sin token.
    authentication_classes = []
    permission_classes = []

    @extend_schema(responses={200: HealthResponseSerializer})
    def get(self, request):
        
        return Response({"status": "ok"})