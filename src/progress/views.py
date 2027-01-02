from bson import ObjectId
from django_mongodb_extensions.rest_framework import ObjectIdField
from drf_spectacular.utils import extend_schema
from rest_framework.request import Request
from rest_framework.status import HTTP_201_CREATED, HTTP_204_NO_CONTENT
from rest_framework.views import APIView, Response

from src.progress.models import BookInfo
from src.progress.serializers import (
    CreateProgressSerializer,
    ProgressSerializer,
    UpdateProgressSerializer,
)
from src.progress.services import ProgressService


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
    
    @extend_schema(responses={201:ProgressSerializer}, request=CreateProgressSerializer)
    def post(self, request: Request):

        user_id: ObjectId = self.object_id_serializer.run_validation(request.user.id)
        serializer = CreateProgressSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        progress_book_info: BookInfo = serializer.validated_data["book_info"]

        progress = self.progress_service.create(user_id, progress_book_info)

        serialized_progress = ProgressSerializer(progress).data
        return Response(data= serialized_progress, status=HTTP_201_CREATED)


class DetailProgressView(APIView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.progress_service = ProgressService()
        self.object_id_serializer = ObjectIdField()

    @extend_schema(responses={200:ProgressSerializer})
    def get(self, request: Request, progress_id: ObjectId):

        user_id: ObjectId = self.object_id_serializer.run_validation(request.user.id)

        progress = self.progress_service.get_by_id(user_id=user_id, progress_id=progress_id)

        return Response(ProgressSerializer(progress).data)

    @extend_schema(request=UpdateProgressSerializer, responses={200:ProgressSerializer})
    def patch(self, request: Request, progress_id:ObjectId):

        user_id: ObjectId = self.object_id_serializer.run_validation(request.user.id)
        new_page = UpdateProgressSerializer(data=request.data)
        new_page.is_valid(raise_exception=True)

        progress = self.progress_service.update(user_id=user_id,progress_id=progress_id,new_page=new_page.validated_data.get("current_page")) 
        
        return Response(ProgressSerializer(progress).data)

    def delete(self, request: Request, progress_id:ObjectId):

        user_id: ObjectId = self.object_id_serializer.run_validation(request.user.id)
        self.progress_service.delete(user_id=user_id, progress_id=progress_id)

        return Response(status=HTTP_204_NO_CONTENT)

