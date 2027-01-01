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
    
    @extend_schema(responses={201:ProgressSerializer})
    def post(self, request: Request):

        user_id: ObjectId = self.object_id_serializer.run_validation(request.user.id)
        serializer = ProgressSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        print(serializer.validated_data.get("current_page"))
        progress: CreateProgressDTO = CreateProgressDTO(**serializer.validated_data)

        progress = self.progress_service.create(user_id, progress)

        serialized_progress = ProgressSerializer(progress).data
        return Response(data= serialized_progress, status=HTTP_201_CREATED)


class DetailProgressView(APIView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.progress = None
        self.progress_service = ProgressService()
        self.object_id_serializer = ObjectIdField()
        with open(DATA_DIR / "progress.json", mode="r", encoding="utf-8") as archivo:
            self.progress = json.load(archivo)[0]
    
    def get(self, request: Request, progress_id: ObjectId):
        return Response(self.progress)

    def patch(self, request: Request, progress_id:ObjectId):

        progress = self.progress_service.update_progress_example(request.data.get("currentPage"), progress_id) 
        
        return Response(progress)

    def delete(self, request: Request, progress_id:ObjectId):

        user_id: ObjectId = self.object_id_serializer.run_validation(request.user.id)
        self.progress_service.delete(user_id=user_id, progress_id=progress_id)

        return Response(status=HTTP_204_NO_CONTENT)

