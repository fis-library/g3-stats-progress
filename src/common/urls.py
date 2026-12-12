from django.urls import path

from src.common.views import HealthView

urlpatterns = [
    path('stats-progress/health/', HealthView.as_view(), name='health'),
]