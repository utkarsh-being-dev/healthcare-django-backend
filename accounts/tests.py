from rest_framework import status
from rest_framework.test import APITestCase


class AuthTests(APITestCase):
    payload = {"name": "Asha", "email": "asha@example.com", "password": "Str0ng-pass-123"}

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
