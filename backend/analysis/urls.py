from django.urls import path
from rest_framework.routers import DefaultRouter

from analysis.views import DashboardView, WeeklyInsightViewSet

router = DefaultRouter()
router.register("insights", WeeklyInsightViewSet, basename="weekly-insight")

urlpatterns = [
    path("dashboard/", DashboardView.as_view(), name="analysis-dashboard"),
] + router.urls
