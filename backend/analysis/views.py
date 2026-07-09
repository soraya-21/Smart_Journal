from datetime import timedelta

from django.db.models import Avg
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from analysis.models import AnalysisStatus, MoodAnalysis, WeeklyInsight
from analysis.serializers import WeeklyInsightSerializer
from analysis.statistics import compute_stats_summary

RANGE_TO_DAYS = {"7d": 7, "30d": 30, "90d": 90, "365d": 365}


class WeeklyInsightViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = WeeklyInsightSerializer

    def get_queryset(self):
        return WeeklyInsight.objects.filter(user=self.request.user)

    @action(detail=False, methods=["get"])
    def latest(self, request):
        insight = self.get_queryset().first()
        if insight is None:
            return Response(None)
        return Response(self.get_serializer(insight).data)


class DashboardView(APIView):
    def get(self, request):
        range_param = request.query_params.get("range", "90d")
        days = RANGE_TO_DAYS.get(range_param, 90)
        period_end = timezone.now().date()
        period_start = period_end - timedelta(days=days)

        stats_summary = compute_stats_summary(request.user, period_start, period_end)

        mood_over_time = list(
            MoodAnalysis.objects.filter(
                entry__user=request.user,
                status=AnalysisStatus.DONE,
                entry__entry_date__gte=period_start,
                entry__entry_date__lte=period_end,
            )
            .values("entry__entry_date")
            .annotate(mood_score=Avg("mood_score"))
            .order_by("entry__entry_date")
        )
        mood_over_time = [
            {"date": row["entry__entry_date"], "mood_score": round(row["mood_score"], 3)}
            for row in mood_over_time
        ]

        latest_insight = (
            WeeklyInsight.objects.filter(user=request.user).order_by("-period_start").first()
        )

        return Response(
            {
                "mood_over_time": mood_over_time,
                "top_themes": stats_summary["top_themes"],
                "day_of_week_stats": stats_summary["day_of_week_mood"],
                "latest_insight": (
                    WeeklyInsightSerializer(latest_insight).data if latest_insight else None
                ),
            }
        )
