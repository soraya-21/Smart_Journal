from rest_framework import serializers

from analysis.models import MoodAnalysis, WeeklyInsight


class MoodAnalysisSerializer(serializers.ModelSerializer):
    class Meta:
        model = MoodAnalysis
        fields = (
            "mood_score",
            "emotions",
            "themes",
            "summary",
            "status",
            "error_message",
            "analyzed_at",
        )


class WeeklyInsightSerializer(serializers.ModelSerializer):
    class Meta:
        model = WeeklyInsight
        fields = (
            "id",
            "period_start",
            "period_end",
            "narrative",
            "llm_patterns",
            "stats_summary",
            "entry_count",
            "status",
            "error_message",
            "created_at",
        )
