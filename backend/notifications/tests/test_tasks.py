from datetime import date, datetime, timezone as dt_timezone
from unittest.mock import MagicMock, patch

from django.test import TestCase
from django.utils import timezone
from pywebpush import WebPushException

from accounts.models import User
from journal.models import JournalEntry
from notifications.models import PushSubscription
from notifications.tasks import send_push_to_user, send_reminder_notifications


class SendReminderNotificationsTests(TestCase):
    def setUp(self):
        # 2026-07-07 16:00 UTC -> 18:00 in Europe/Paris (UTC+2 in summer)
        self.fixed_now = datetime(2026, 7, 7, 16, 0, tzinfo=dt_timezone.utc)

    def _subscribe(self, user):
        PushSubscription.objects.create(
            user=user, endpoint=f"https://push.example.com/{user.id}", p256dh="p", auth="a"
        )

    @patch("notifications.tasks.send_push_to_user.delay")
    @patch("django.utils.timezone.now")
    def test_sends_only_to_users_at_18h_local(self, mock_now, mock_delay):
        mock_now.return_value = self.fixed_now

        paris_user = User.objects.create_user(
            email="paris@example.com", password="S3cure-Pass!", timezone="Europe/Paris"
        )
        utc_user = User.objects.create_user(
            email="utc@example.com", password="S3cure-Pass!", timezone="UTC"
        )
        self._subscribe(paris_user)
        self._subscribe(utc_user)

        send_reminder_notifications()

        mock_delay.assert_called_once_with(paris_user.id)

    @patch("notifications.tasks.send_push_to_user.delay")
    @patch("django.utils.timezone.now")
    def test_skips_user_who_already_journaled_today(self, mock_now, mock_delay):
        mock_now.return_value = self.fixed_now

        paris_user = User.objects.create_user(
            email="paris@example.com", password="S3cure-Pass!", timezone="Europe/Paris"
        )
        self._subscribe(paris_user)
        JournalEntry.objects.create(user=paris_user, entry_date=date(2026, 7, 7), content="Done")

        send_reminder_notifications()

        mock_delay.assert_not_called()

    @patch("notifications.tasks.send_push_to_user.delay")
    @patch("django.utils.timezone.now")
    def test_ignores_users_without_subscriptions(self, mock_now, mock_delay):
        mock_now.return_value = self.fixed_now
        User.objects.create_user(
            email="paris@example.com", password="S3cure-Pass!", timezone="Europe/Paris"
        )

        send_reminder_notifications()

        mock_delay.assert_not_called()


class SendPushToUserTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="alice@example.com", password="S3cure-Pass!")

    @patch("notifications.tasks.webpush")
    def test_send_success(self, mock_webpush):
        PushSubscription.objects.create(
            user=self.user, endpoint="https://push.example.com/a", p256dh="p", auth="a"
        )
        send_push_to_user(self.user.id)
        mock_webpush.assert_called_once()
        self.assertEqual(PushSubscription.objects.count(), 1)

    @patch("notifications.tasks.webpush")
    def test_expired_subscription_is_deleted(self, mock_webpush):
        PushSubscription.objects.create(
            user=self.user, endpoint="https://push.example.com/a", p256dh="p", auth="a"
        )
        response = MagicMock(status_code=410)
        mock_webpush.side_effect = WebPushException("gone", response=response)

        send_push_to_user(self.user.id)

        self.assertEqual(PushSubscription.objects.count(), 0)

    @patch("notifications.tasks.webpush")
    def test_other_failure_keeps_subscription(self, mock_webpush):
        PushSubscription.objects.create(
            user=self.user, endpoint="https://push.example.com/a", p256dh="p", auth="a"
        )
        response = MagicMock(status_code=500)
        mock_webpush.side_effect = WebPushException("server error", response=response)

        send_push_to_user(self.user.id)

        self.assertEqual(PushSubscription.objects.count(), 1)
