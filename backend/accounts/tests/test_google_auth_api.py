from unittest.mock import patch

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User


class GoogleAuthApiTests(APITestCase):
    def setUp(self):
        self.url = reverse("auth-google")

    @patch("accounts.views.google_id_token.verify_oauth2_token")
    def test_google_login_new_user_creates_account(self, mock_verify):
        mock_verify.return_value = {
            "email": "alice@example.com",
            "email_verified": True,
        }
        response = self.client.post(self.url, {"id_token": "fake-token"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        user = User.objects.get(email="alice@example.com")
        self.assertFalse(user.has_usable_password())

    @patch("accounts.views.google_id_token.verify_oauth2_token")
    def test_google_login_existing_user_logs_in(self, mock_verify):
        User.objects.create_user(email="alice@example.com", password="S3cure-Pass!")
        mock_verify.return_value = {
            "email": "alice@example.com",
            "email_verified": True,
        }
        response = self.client.post(self.url, {"id_token": "fake-token"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(User.objects.filter(email="alice@example.com").count(), 1)
        self.assertIn("access", response.data)

    @patch("accounts.views.google_id_token.verify_oauth2_token")
    def test_google_login_unverified_email_rejected(self, mock_verify):
        mock_verify.return_value = {
            "email": "alice@example.com",
            "email_verified": False,
        }
        response = self.client.post(self.url, {"id_token": "fake-token"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(User.objects.filter(email="alice@example.com").exists())

    @patch("accounts.views.google_id_token.verify_oauth2_token")
    def test_google_login_invalid_token(self, mock_verify):
        mock_verify.side_effect = ValueError("Invalid token")
        response = self.client.post(self.url, {"id_token": "bad-token"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_google_login_missing_token(self):
        response = self.client.post(self.url, {})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
