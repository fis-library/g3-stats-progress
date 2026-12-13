import json

from rest_framework.request import Request
from rest_framework.views import APIView, Response

from src.common.utils import DATA_DIR


class ProgressView(APIView):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.books = None
        with open(DATA_DIR / "progress.json", mode="r", encoding="utf-8") as archivo:
            self.books = json.load(archivo)

    def get(self, request):
        #TODO Autentication
        
        return Response(self.books)

    def post(self, request: Request):

        mock_progress =   {
            "_id": "675a00000000000000000005",
            "userId": "user_003",
            "bookInfo": request.data,
            "currentPage": 35,
            "startedAt": "2026-11-15T10:30:00.000Z",
            "lastUpdated": "2026-12-10T16:45:00.000Z",
            "completedAt": None
        }
        
        return Response(data= mock_progress)
