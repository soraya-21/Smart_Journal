from datetime import date, timedelta

from django.test import TestCase

from accounts.models import User
from analysis.models import AnalysisStatus, MoodAnalysis
from analysis.statistics import compute_stats_summary
from journal.models import JournalEntry


class ComputeStatsSummaryTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="alice@example.com", password="S3cure-Pass!")

    def _add_entry(self, entry_date, mood_score, themes):
        entry = JournalEntry.objects.create(
            user=self.user, entry_date=entry_date, content="entry"
        )
        MoodAnalysis.objects.create(
            entry=entry, mood_score=mood_score, themes=themes, status=AnalysisStatus.DONE
        )

    def test_empty_period_returns_empty_summary(self):
        summary = compute_stats_summary(self.user, date(2026, 1, 1), date(2026, 1, 7))
        self.assertEqual(summary["day_of_week_mood"], {})
        self.assertEqual(summary["top_themes"], [])
        self.assertIsNone(summary["trend"]["slope"])

    def test_day_of_week_and_theme_aggregation(self):
        monday = date(2026, 6, 1)  # 2026-06-01 is a Monday
        self._add_entry(monday, 0.5, ["work", "sleep"])
        self._add_entry(monday + timedelta(days=7), -0.5, ["work"])

        summary = compute_stats_summary(self.user, monday, monday + timedelta(days=13))

        self.assertAlmostEqual(summary["day_of_week_mood"]["Monday"], 0.0)
        self.assertEqual(summary["top_themes"][0], {"theme": "work", "count": 2})

    def test_trend_slope_direction(self):
        start = date(2026, 6, 1)
        for i, score in enumerate([-0.5, -0.2, 0.1, 0.4]):
            self._add_entry(start + timedelta(days=i), score, [])

        summary = compute_stats_summary(self.user, start, start + timedelta(days=3))
        self.assertGreater(summary["trend"]["slope"], 0)
        self.assertEqual(len(summary["trend"]["rolling_mean"]), 4)

    def test_only_done_analyses_are_counted(self):
        entry = JournalEntry.objects.create(user=self.user, entry_date=date(2026, 6, 1), content="x")
        MoodAnalysis.objects.create(entry=entry, status=AnalysisStatus.PENDING)

        summary = compute_stats_summary(self.user, date(2026, 6, 1), date(2026, 6, 1))
        self.assertEqual(summary["day_of_week_mood"], {})

    def test_multiple_entries_same_day_are_averaged_before_weekday_aggregation(self):
        monday_one_entry = date(2026, 6, 1)  # Monday, 1 entry, score 1.0
        monday_two_entries = monday_one_entry + timedelta(days=7)  # next Monday, 2 entries, score 0.0 each
        self._add_entry(monday_one_entry, 1.0, [])
        self._add_entry(monday_two_entries, 0.0, [])
        self._add_entry(monday_two_entries, 0.0, [])

        summary = compute_stats_summary(
            self.user, monday_one_entry, monday_two_entries + timedelta(days=1)
        )

        # Per-day means are [1.0, 0.0] -> weekday average 0.5, not the raw
        # per-entry average (1.0 + 0.0 + 0.0) / 3 = 0.33 which would let the
        # busier day unfairly outweigh the quieter one.
        self.assertAlmostEqual(summary["day_of_week_mood"]["Monday"], 0.5)
        self.assertEqual(len(summary["trend"]["rolling_mean"]), 2)
