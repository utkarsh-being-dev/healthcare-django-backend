from rest_framework.test import APITestCase

from accounts.models import User

from .models import Patient


class PatientTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user("a@example.com", "pass", name="A")
        self.other = User.objects.create_user("b@example.com", "pass", name="B")
        self.client.force_authenticate(self.user)

    def test_login_required(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get("/api/patients/").status_code, 401)

    def test_create_update_delete(self):
        data = {"name": "Ravi", "age": 30, "gender": "male"}
        response = self.client.post("/api/patients/", data)
        self.assertEqual(response.status_code, 201)
        url = f"/api/patients/{response.data['id']}/"

        response = self.client.put(url, {**data, "age": 31})
        self.assertEqual(response.data["age"], 31)
        self.assertEqual(self.client.delete(url).status_code, 204)

    def test_invalid_age_and_phone(self):
        response = self.client.post(
            "/api/patients/", {"name": "X", "age": 500, "gender": "male", "phone": "abc"}
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("age", response.data)
        self.assertIn("phone", response.data)

    def test_cannot_access_another_users_patient(self):
        patient = Patient.objects.create(
            created_by=self.other, name="Hidden", age=40, gender="female"
        )
        url = f"/api/patients/{patient.id}/"
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.delete(url).status_code, 404)
        self.assertEqual(self.client.get("/api/patients/").data, [])
