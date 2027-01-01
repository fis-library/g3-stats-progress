import json

from bson import ObjectId
from django_mongodb_extensions.rest_framework import ObjectIdField
from drf_spectacular.utils import extend_schema
from rest_framework.request import Request
from rest_framework.status import HTTP_201_CREATED, HTTP_204_NO_CONTENT
from rest_framework.views import APIView, Response

from src.common.utils import DATA_DIR
from src.progress.dtos import CreateProgressDTO
from src.progress.serializers import ProgressSerializer
from src.progress.services import ProgressService

#TODO Autentication and logic

class ProgressView(APIView):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.progress_service = ProgressService()
        self.object_id_serializer = ObjectIdField()

    @extend_schema(responses={200:ProgressSerializer(many=True)})
    def get(self, request: Request):
        user_id: ObjectId = self.object_id_serializer.run_validation(request.user.id)

        user_progresses = self.progress_service.get_user_progress(user_id)

        res = ProgressSerializer(user_progresses, many=True).data
        
        return Response(data=res)
    
    @extend_schema(responses={201: dict})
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
        
        return Response(data= mock_progress, status=HTTP_201_CREATED)


class DetailProgressView(APIView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.progress = None
        self.progress_service = ProgressService()
        with open(DATA_DIR / "progress.json", mode="r", encoding="utf-8") as archivo:
            self.progress = json.load(archivo)[0]
    
    def get(self, request: Request, progress_id: str):
        return Response(self.progress)

    def patch(self, request: Request, progress_id:str):

        progress = self.progress_service.update_progress(request.data.get("currentPage"), progress_id) 
        
        return Response(progress)

    def delete(self, request: Request, progress_id):

        return Response(status=HTTP_204_NO_CONTENT)

