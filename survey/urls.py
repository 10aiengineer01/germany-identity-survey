from django.urls import path

from .views import (
    AdminDashboardView,
    AttemptCreateAPIView,
    IndexView,
    QuestionListAPIView,
)

urlpatterns = [
    path("", IndexView.as_view(), name="home"),
    path("api/questions/", QuestionListAPIView.as_view(), name="api-questions"),
    path("api/attempts/", AttemptCreateAPIView.as_view(), name="api-attempts"),
    path("dashboard/", AdminDashboardView.as_view(), name="dashboard"),
]
