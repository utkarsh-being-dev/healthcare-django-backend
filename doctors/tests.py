from rest_framework.test import APITestCase

from accounts.models import User


class DoctorTests(APITestCase):
    data = {"name": "Dr. Mehta", "specialization": "Cardiology", "email": "mehta@example.com"}

    def setUp(self):
        self.user = User.objects.create_user("a@example.com", "pass", name="A")
        self.other = User.objects.create_user("b@example.com", "pass", name="B")
        self.client.force_authenticate(self.user)
        self.url = f"/api/doctors/{self.client.post('/api/doctors/', self.data).data['id']}/"

    def test_other_users_can_read_but_not_modify(self):
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(self.url).status_code, 200)
        self.assertEqual(self.client.put(self.url, self.data).status_code, 403)
        self.assertEqual(self.client.delete(self.url).status_code, 403)

    def test_filter_by_specialization(self):
        self.client.post(
            "/api/doctors/",
            {"name": "Dr. Rao", "specialization": "Dermatology", "email": "rao@example.com"},
        )
        response = self.client.get("/api/doctors/?specialization=cardio")
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["name"], "Dr. Mehta")
        self.assertEqual(self.client.get("/api/doctors/").data["count"], 2)

    def test_creator_can_update(self):
        response = self.client.put(self.url, {**self.data, "experience_years": 8})
        self.assertEqual(response.data["experience_years"], 8)

    def test_email_must_be_unique(self):
        response = self.client.post("/api/doctors/", {**self.data, "email": "MEHTA@example.com"})
        self.assertEqual(response.status_code, 400)

    def test_invalid_phone_is_rejected(self):
        response = self.client.post(
            "/api/doctors/", {**self.data, "email": "new@example.com", "phone": "12ab"}
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("phone", response.data)

    def test_login_required(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get("/api/doctors/").status_code, 401)
