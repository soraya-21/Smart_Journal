from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from notifications.models import PushSubscription


class NotificationsApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="alice@example.com", password="S3cure-Pass!")
        self.other_user = User.objects.create_user(email="bob@example.com", password="S3cure-Pass!")
        self.client.force_authenticate(user=self.user)
        self.subscribe_url = reverse("notifications-subscribe")
        self.unsubscribe_url = reverse("notifications-unsubscribe")

    def _payload(self, endpoint="https://push.example.com/abc"):
        return {
            "endpoint": endpoint,
            "keys": {"p256dh": "p256dh-value", "auth": "auth-value"},
        }

    def test_subscribe_creates_subscription(self):
        response = self.client.post(self.subscribe_url, self._payload(), format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(PushSubscription.objects.filter(user=self.user).count(), 1)

    def test_subscribe_same_endpoint_updates_not_duplicates(self):
        self.client.post(self.subscribe_url, self._payload(), format="json")
        response = self.client.post(
            self.subscribe_url,
            {**self._payload(), "keys": {"p256dh": "new-p256dh", "auth": "new-auth"}},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(PushSubscription.objects.count(), 1)
        self.assertEqual(PushSubscription.objects.get().p256dh, "new-p256dh")

    def test_unsubscribe_deletes_subscription(self):
        self.client.post(self.subscribe_url, self._payload(), format="json")
        response = self.client.delete(
            self.unsubscribe_url,
            {"endpoint": "https://push.example.com/abc"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(PushSubscription.objects.count(), 0)

    def test_unsubscribe_missing_endpoint_is_idempotent(self):
        response = self.client.delete(
            self.unsubscribe_url,
            {"endpoint": "https://push.example.com/does-not-exist"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_users_cannot_unsubscribe_others_subscription(self):
        PushSubscription.objects.create(
            user=self.other_user,
            endpoint="https://push.example.com/other",
            p256dh="p",
            auth="a",
        )
        response = self.client.delete(
            self.unsubscribe_url,
            {"endpoint": "https://push.example.com/other"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(PushSubscription.objects.filter(user=self.other_user).count(), 1)
