from django.contrib import admin

from analysis.models import MoodAnalysis, WeeklyInsight


@admin.register(MoodAnalysis)
class MoodAnalysisAdmin(admin.ModelAdmin):
    list_display = ("entry", "status", "mood_score", "analyzed_at")
    list_filter = ("status",)


@admin.register(WeeklyInsight)
class WeeklyInsightAdmin(admin.ModelAdmin):
    list_display = ("user", "period_start", "period_end", "status", "entry_count")
    list_filter = ("status",)
