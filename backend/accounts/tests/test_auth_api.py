from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User


class AuthApiTests(APITestCase):
    def setUp(self):
        self.register_url = reverse("auth-register")
        self.login_url = reverse("auth-login")
        self.refresh_url = reverse("auth-refresh")
        self.me_url = reverse("auth-me")

    def test_register_success(self):
        response = self.client.post(
            self.register_url,
            {"email": "alice@example.com", "password": "S3cure-Pass!"},
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertTrue(User.objects.filter(email="alice@example.com").exists())

    def test_register_duplicate_email(self):
        User.objects.create_user(email="alice@example.com", password="S3cure-Pass!")
        response = self.client.post(
            self.register_url,
            {"email": "alice@example.com", "password": "Another-Pass!"},
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_success(self):
        User.objects.create_user(email="alice@example.com", password="S3cure-Pass!")
        response = self.client.post(
            self.login_url, {"email": "alice@example.com", "password": "S3cure-Pass!"}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_login_wrong_password(self):
        User.objects.create_user(email="alice@example.com", password="S3cure-Pass!")
        response = self.client.post(
            self.login_url, {"email": "alice@example.com", "password": "wrong"}
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_refresh_token(self):
        User.objects.create_user(email="alice@example.com", password="S3cure-Pass!")
        login_response = self.client.post(
            self.login_url, {"email": "alice@example.com", "password": "S3cure-Pass!"}
        )
        response = self.client.post(
            self.refresh_url, {"refresh": login_response.data["refresh"]}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)

    def test_me_requires_authentication(self):
        response = self.client.get(self.me_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_me_returns_current_user(self):
        user = User.objects.create_user(email="alice@example.com", password="S3cure-Pass!")
        login_response = self.client.post(
            self.login_url, {"email": "alice@example.com", "password": "S3cure-Pass!"}
        )
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {login_response.data['access']}"
        )
        response = self.client.get(self.me_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["email"], user.email)
        self.assertTrue(response.data["has_usable_password"])

    def test_me_reports_no_usable_password_for_google_only_account(self):
        user = User.objects.create_user(email="alice@example.com", password=None)
        self.client.force_authenticate(user=user)
        response = self.client.get(self.me_url)
        self.assertFalse(response.data["has_usable_password"])


class UpdateProfileApiTests(APITestCase):
    def setUp(self):
        self.me_url = reverse("auth-me")
        self.user = User.objects.create_user(email="alice@example.com", password="S3cure-Pass!")
        self.client.force_authenticate(user=self.user)

    def test_update_timezone_success(self):
        response = self.client.patch(self.me_url, {"timezone": "Europe/Paris"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.timezone, "Europe/Paris")

    def test_update_timezone_invalid_rejected(self):
        response = self.client.patch(self.me_url, {"timezone": "Not/A_Zone"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class ChangePasswordApiTests(APITestCase):
    def setUp(self):
        self.url = reverse("auth-change-password")
        self.user = User.objects.create_user(email="alice@example.com", password="Old-Pass123!")
        self.client.force_authenticate(user=self.user)

    def test_change_password_success(self):
        response = self.client.post(
            self.url, {"old_password": "Old-Pass123!", "new_password": "New-Pass456!"}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("New-Pass456!"))

    def test_change_password_wrong_old_password(self):
        response = self.client.post(
            self.url, {"old_password": "wrong", "new_password": "New-Pass456!"}
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_change_password_weak_new_password_rejected(self):
        response = self.client.post(
            self.url, {"old_password": "Old-Pass123!", "new_password": "12345"}
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_change_password_rejected_for_google_only_account(self):
        google_user = User.objects.create_user(email="bob@example.com", password=None)
        self.client.force_authenticate(user=google_user)
        response = self.client.post(
            self.url, {"old_password": "anything", "new_password": "New-Pass456!"}
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
