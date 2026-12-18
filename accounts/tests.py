from unittest.mock import patch

from django.core.cache import cache
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework.throttling import ScopedRateThrottle


class AuthTests(APITestCase):
    payload = {"name": "Asha", "email": "asha@example.com", "password": "Str0ng-pass-123"}

    def setUp(self):
        cache.clear()  # throttle counters live in the cache

    def test_register_and_login(self):
        response = self.client.post("/api/auth/register/", self.payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertNotIn("password", response.data)

        response = self.client.post(
            "/api/auth/login/", {"email": "ASHA@example.com", "password": "Str0ng-pass-123"}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)

    def test_duplicate_email_is_rejected(self):
        self.client.post("/api/auth/register/", self.payload)
        response = self.client.post(
            "/api/auth/register/", {**self.payload, "email": "Asha@Example.com"}
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_weak_password_is_rejected(self):
        response = self.client.post("/api/auth/register/", {**self.payload, "password": "123"})
        self.assertIn("password", response.data)

    def test_wrong_password_cannot_log_in(self):
        self.client.post("/api/auth/register/", self.payload)
        response = self.client.post(
            "/api/auth/login/", {"email": "asha@example.com", "password": "nope"}
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_is_rate_limited(self):
        credentials = {"email": "asha@example.com", "password": "wrong"}
        with patch.dict(ScopedRateThrottle.THROTTLE_RATES, {"auth": "3/min"}):
            for _ in range(3):
                response = self.client.post("/api/auth/login/", credentials)
                self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
            response = self.client.post("/api/auth/login/", credentials)
        self.assertEqual(response.status_code, status.HTTP_429_TOO_MANY_REQUESTS)

    def test_refresh_token_returns_new_access_token(self):
        self.client.post("/api/auth/register/", self.payload)
        login = self.client.post(
            "/api/auth/login/", {"email": "asha@example.com", "password": "Str0ng-pass-123"}
        )
        response = self.client.post("/api/auth/refresh/", {"refresh": login.data["refresh"]})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)

    def test_missing_fields_are_reported(self):
        response = self.client.post("/api/auth/register/", {"email": "x@example.com"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("name", response.data)
        self.assertIn("password", response.data)

    def test_root_lists_endpoints(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("login", response.json()["endpoints"])
