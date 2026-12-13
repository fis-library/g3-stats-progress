from django.urls import path

from src.progress.views import DetailProgressView, ProgressView

urlpatterns = [
    path('progress/', ProgressView.as_view(), name="progress"),
    path('progress/<str:progress_id>', DetailProgressView.as_view(), name="progress-detail"),
]