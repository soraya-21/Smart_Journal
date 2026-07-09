from unittest.mock import patch

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from analysis.models import AnalysisStatus, MoodAnalysis
from journal.models import JournalEntry


class JournalEntryApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="alice@example.com", password="S3cure-Pass!")
        self.other_user = User.objects.create_user(email="bob@example.com", password="S3cure-Pass!")
        self.client.force_authenticate(user=self.user)
        self.list_url = reverse("journal-entry-list")

    def detail_url(self, entry_id):
        return reverse("journal-entry-detail", args=[entry_id])

    @patch("journal.views.analyze_journal_entry.delay")
    def test_create_entry_triggers_analysis(self, mock_delay):
        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(
                self.list_url, {"entry_date": "2026-07-01", "content": "Feeling good today."}
            )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        entry = JournalEntry.objects.get(user=self.user, entry_date="2026-07-01")
        mock_delay.assert_called_once_with(entry.id)

    @patch("journal.views.analyze_journal_entry.delay")
    def test_create_multiple_entries_same_date_allowed(self, mock_delay):
        with self.captureOnCommitCallbacks(execute=True):
            first = self.client.post(
                self.list_url, {"entry_date": "2026-07-01", "content": "First"}
            )
            second = self.client.post(
                self.list_url, {"entry_date": "2026-07-01", "content": "Second"}
            )
        self.assertEqual(first.status_code, status.HTTP_201_CREATED)
        self.assertEqual(second.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            JournalEntry.objects.filter(user=self.user, entry_date="2026-07-01").count(), 2
        )

    def test_list_filtered_by_date_range(self):
        JournalEntry.objects.create(user=self.user, entry_date="2026-06-01", content="Old")
        JournalEntry.objects.create(user=self.user, entry_date="2026-07-01", content="New")
        response = self.client.get(self.list_url, {"date_from": "2026-06-15"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        dates = [item["entry_date"] for item in response.data]
        self.assertEqual(dates, ["2026-07-01"])

    def test_retrieve_includes_analysis(self):
        entry = JournalEntry.objects.create(user=self.user, entry_date="2026-07-01", content="Hi")
        response = self.client.get(self.detail_url(entry.id))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("analysis", response.data)
        self.assertIsNone(response.data["analysis"])

    @patch("journal.views.analyze_journal_entry.delay")
    def test_update_reanalyzes(self, mock_delay):
        entry = JournalEntry.objects.create(user=self.user, entry_date="2026-07-01", content="Hi")
        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.patch(self.detail_url(entry.id), {"content": "Updated"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        mock_delay.assert_called_once_with(entry.id)

    def test_delete_entry(self):
        entry = JournalEntry.objects.create(user=self.user, entry_date="2026-07-01", content="Hi")
        response = self.client.delete(self.detail_url(entry.id))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(JournalEntry.objects.filter(id=entry.id).exists())

    def test_list_filtered_by_theme(self):
        work_entry = JournalEntry.objects.create(
            user=self.user, entry_date="2026-07-01", content="Busy day"
        )
        MoodAnalysis.objects.create(
            entry=work_entry, themes=["work stress", "sleep"], status=AnalysisStatus.DONE
        )
        rest_entry = JournalEntry.objects.create(
            user=self.user, entry_date="2026-07-02", content="Relaxing day"
        )
        MoodAnalysis.objects.create(
            entry=rest_entry, themes=["rest"], status=AnalysisStatus.DONE
        )

        response = self.client.get(self.list_url, {"theme": "work stress"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        ids = [item["id"] for item in response.data]
        self.assertEqual(ids, [work_entry.id])

    def test_users_cannot_see_others_entries(self):
        other_entry = JournalEntry.objects.create(
            user=self.other_user, entry_date="2026-07-01", content="Secret"
        )
        response = self.client.get(self.detail_url(other_entry.id))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        list_response = self.client.get(self.list_url)
        self.assertEqual(len(list_response.data), 0)
