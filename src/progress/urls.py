from django.urls import path

from src.progress.views import ProgressView

urlpatterns = [
    path('progress/', ProgressView.as_view(), name="progress")
]