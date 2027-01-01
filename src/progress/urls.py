from django.urls import path, register_converter

from src.common.utils import ObjectIdConverter
from src.progress.views import DetailProgressView, ProgressView
from src.stats.views import StatsView

register_converter(ObjectIdConverter,type_name="objectid")

urlpatterns = [
    path('progress/', ProgressView.as_view(), name="progress"),
    path('progress/<objectid:progress_id>', DetailProgressView.as_view(), name="progress-detail"),
    path('statistics/', StatsView.as_view(), name="statistics"),
]