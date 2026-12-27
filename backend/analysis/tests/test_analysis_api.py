from datetime import timedelta

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from analysis.models import AnalysisStatus, MoodAnalysis, WeeklyInsight
from journal.models import JournalEntry

# Inside the dashboard's default 90-day window, whatever day the tests run.
RECENT_DATE = timezone.now().date() - timedelta(days=1)


class WeeklyInsightApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="alice@example.com", password="S3cure-Pass!")
        self.other_user = User.objects.create_user(email="bob@example.com", password="S3cure-Pass!")
        self.client.force_authenticate(user=self.user)

    def test_list_only_returns_own_insights(self):
        WeeklyInsight.objects.create(
            user=self.user, period_start="2026-06-01", period_end="2026-06-07",
            status=AnalysisStatus.DONE, entry_count=3,
        )
        WeeklyInsight.objects.create(
            user=self.other_user, period_start="2026-06-01", period_end="2026-06-07",
            status=AnalysisStatus.DONE, entry_count=5,
        )
        response = self.client.get(reverse("weekly-insight-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_retrieve_insight(self):
        insight = WeeklyInsight.objects.create(
            user=self.user, period_start="2026-06-01", period_end="2026-06-07",
            status=AnalysisStatus.DONE, entry_count=3, narrative="Good week",
        )
        response = self.client.get(reverse("weekly-insight-detail", args=[insight.id]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["narrative"], "Good week")

    def test_latest_returns_most_recent(self):
        WeeklyInsight.objects.create(
            user=self.user, period_start="2026-06-01", period_end="2026-06-07",
            status=AnalysisStatus.DONE, entry_count=3,
        )
        newest = WeeklyInsight.objects.create(
            user=self.user, period_start="2026-06-08", period_end="2026-06-14",
            status=AnalysisStatus.DONE, entry_count=4,
        )
        response = self.client.get(reverse("weekly-insight-latest"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], newest.id)

    def test_latest_returns_none_when_no_insights(self):
        response = self.client.get(reverse("weekly-insight-latest"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsNone(response.data)


class DashboardApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="alice@example.com", password="S3cure-Pass!")
        self.client.force_authenticate(user=self.user)
        self.url = reverse("analysis-dashboard")

    def test_dashboard_empty_state(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["mood_over_time"], [])
        self.assertEqual(response.data["top_themes"], [])
        self.assertIsNone(response.data["latest_insight"])

    def test_dashboard_with_data(self):
        entry = JournalEntry.objects.create(
            user=self.user, entry_date=RECENT_DATE, content="Great day"
        )
        MoodAnalysis.objects.create(
            entry=entry, mood_score=0.5, themes=["work"], status=AnalysisStatus.DONE
        )

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["mood_over_time"]), 1)
        self.assertEqual(response.data["top_themes"][0]["theme"], "work")

    def test_dashboard_averages_multiple_entries_same_day(self):
        entry_one = JournalEntry.objects.create(
            user=self.user, entry_date=RECENT_DATE, content="Good morning"
        )
        entry_two = JournalEntry.objects.create(
            user=self.user, entry_date=RECENT_DATE, content="Rough evening"
        )
        MoodAnalysis.objects.create(entry=entry_one, mood_score=0.8, status=AnalysisStatus.DONE)
        MoodAnalysis.objects.create(entry=entry_two, mood_score=0.2, status=AnalysisStatus.DONE)

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["mood_over_time"]), 1)
        self.assertAlmostEqual(response.data["mood_over_time"][0]["mood_score"], 0.5)
