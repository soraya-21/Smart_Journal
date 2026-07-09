import logging
from datetime import timedelta

from celery import shared_task
from django.contrib.auth import get_user_model
from django.utils import timezone

from analysis.llm.client import LLMAnalysisError
from analysis.llm.entry_analysis import analyze_entry
from analysis.llm.weekly_synthesis import synthesize_weekly
from analysis.models import AnalysisStatus, MoodAnalysis, WeeklyInsight
from analysis.statistics import compute_stats_summary
from journal.models import JournalEntry

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    autoretry_for=(LLMAnalysisError,),
    retry_backoff=True,
    max_retries=3,
    soft_time_limit=90,
)
def analyze_journal_entry(self, entry_id: int):
    try:
        entry = JournalEntry.objects.get(id=entry_id)
    except JournalEntry.DoesNotExist:
        logger.warning("JournalEntry %s no longer exists, skipping analysis", entry_id)
        return

    analysis, _ = MoodAnalysis.objects.get_or_create(entry=entry)

    try:
        result = analyze_entry(entry.content)
    except LLMAnalysisError as exc:
        analysis.status = AnalysisStatus.FAILED
        analysis.error_message = str(exc)
        analysis.save(update_fields=["status", "error_message"])
        raise

    analysis.mood_score = result["mood_score"]
    analysis.emotions = result["emotions"]
    analysis.themes = result["themes"]
    analysis.summary = result["summary"]
    analysis.raw_llm_response = result["raw"]
    analysis.status = AnalysisStatus.DONE
    analysis.error_message = ""
    analysis.analyzed_at = timezone.now()
    analysis.save()


@shared_task(
    autoretry_for=(LLMAnalysisError,),
    retry_backoff=True,
    max_retries=3,
    soft_time_limit=120,
)
def generate_weekly_insight(user_id: int, period_start_iso: str, period_end_iso: str):
    User = get_user_model()
    user = User.objects.get(id=user_id)
    period_start = timezone.datetime.fromisoformat(period_start_iso).date()
    period_end = timezone.datetime.fromisoformat(period_end_iso).date()

    insight, _ = WeeklyInsight.objects.get_or_create(
        user=user, period_start=period_start, defaults={"period_end": period_end}
    )

    entries = (
        JournalEntry.objects.filter(
            user=user, entry_date__gte=period_start, entry_date__lte=period_end
        )
        .select_related("analysis")
        .order_by("entry_date")
    )
    insight.entry_count = entries.count()

    if insight.entry_count == 0:
        insight.status = AnalysisStatus.FAILED
        insight.error_message = "No entries in period"
        insight.save()
        return

    stats_summary = compute_stats_summary(user, period_start, period_end)

    entries_payload = [
        {
            "entry_date": e.entry_date.isoformat(),
            "mood_score": getattr(e.analysis, "mood_score", None) if hasattr(e, "analysis") else None,
            "emotions": getattr(e.analysis, "emotions", {}) if hasattr(e, "analysis") else {},
            "themes": getattr(e.analysis, "themes", []) if hasattr(e, "analysis") else [],
        }
        for e in entries
    ]

    try:
        result = synthesize_weekly(entries_payload, stats_summary)
    except LLMAnalysisError as exc:
        insight.status = AnalysisStatus.FAILED
        insight.error_message = str(exc)
        insight.stats_summary = stats_summary
        insight.save()
        raise

    insight.narrative = result["narrative"]
    insight.llm_patterns = result["patterns"]
    insight.stats_summary = stats_summary
    insight.raw_llm_response = result["raw"]
    insight.status = AnalysisStatus.DONE
    insight.error_message = ""
    insight.save()


@shared_task
def generate_weekly_insights_for_all_users():
    User = get_user_model()
    period_end = timezone.now().date() - timedelta(days=1)
    period_start = period_end - timedelta(days=6)

    user_ids = (
        JournalEntry.objects.filter(entry_date__gte=period_start, entry_date__lte=period_end)
        .values_list("user_id", flat=True)
        .distinct()
    )
    for user_id in user_ids:
        generate_weekly_insight.delay(user_id, period_start.isoformat(), period_end.isoformat())
