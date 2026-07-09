from django.conf import settings
from django.db import models

from journal.models import JournalEntry


class AnalysisStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    DONE = "done", "Done"
    FAILED = "failed", "Failed"


class MoodAnalysis(models.Model):
    entry = models.OneToOneField(
        JournalEntry, related_name="analysis", on_delete=models.CASCADE
    )
    mood_score = models.FloatField(null=True, blank=True)
    emotions = models.JSONField(default=dict, blank=True)
    themes = models.JSONField(default=list, blank=True)
    summary = models.TextField(blank=True)
    raw_llm_response = models.JSONField(null=True, blank=True)
    status = models.CharField(
        max_length=16, choices=AnalysisStatus.choices, default=AnalysisStatus.PENDING
    )
    error_message = models.TextField(blank=True)
    analyzed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"MoodAnalysis(entry={self.entry_id}, status={self.status})"


class WeeklyInsight(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="weekly_insights", on_delete=models.CASCADE
    )
    period_start = models.DateField()
    period_end = models.DateField()
    narrative = models.TextField(blank=True)
    llm_patterns = models.JSONField(default=list, blank=True)
    stats_summary = models.JSONField(default=dict, blank=True)
    entry_count = models.IntegerField(default=0)
    raw_llm_response = models.JSONField(null=True, blank=True)
    status = models.CharField(
        max_length=16, choices=AnalysisStatus.choices, default=AnalysisStatus.PENDING
    )
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "period_start")
        ordering = ["-period_start"]

    def __str__(self):
        return f"WeeklyInsight(user={self.user_id}, period_start={self.period_start})"
