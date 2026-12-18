from rest_framework.test import APITestCase

from accounts.models import User
from doctors.models import Doctor
from patients.models import Patient


class MappingTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user("a@example.com", "pass", name="A")
        self.other = User.objects.create_user("b@example.com", "pass", name="B")
        self.patient = Patient.objects.create(
            created_by=self.user, name="Ravi", age=30, gender="male"
        )
        self.doctor = Doctor.objects.create(
            created_by=self.other, name="Dr. Mehta", specialization="ENT", email="m@example.com"
        )
        self.data = {"patient": self.patient.id, "doctor": self.doctor.id}
        self.client.force_authenticate(self.user)

    def test_assign_list_and_remove(self):
        response = self.client.post("/api/mappings/", self.data)
        self.assertEqual(response.status_code, 201)
        mapping_id = response.data["id"]

        response = self.client.get(f"/api/mappings/{self.patient.id}/")
        self.assertEqual(response.data[0]["doctor"]["name"], "Dr. Mehta")

        self.assertEqual(self.client.delete(f"/api/mappings/{mapping_id}/").status_code, 204)
        self.assertEqual(self.client.get("/api/mappings/").data["results"], [])

    def test_same_doctor_cannot_be_assigned_twice(self):
        self.client.post("/api/mappings/", self.data)
        self.assertEqual(self.client.post("/api/mappings/", self.data).status_code, 400)

    def test_assigned_patient_and_doctor_cannot_be_deleted(self):
        mapping_id = self.client.post("/api/mappings/", self.data).data["id"]

        response = self.client.delete(f"/api/patients/{self.patient.id}/")
        self.assertEqual(response.status_code, 409)

        self.client.force_authenticate(self.other)
        response = self.client.delete(f"/api/doctors/{self.doctor.id}/")
        self.assertEqual(response.status_code, 409)
        self.assertTrue(Doctor.objects.filter(id=self.doctor.id).exists())

        # once the assignment is removed, deleting works again
        self.client.force_authenticate(self.user)
        self.client.delete(f"/api/mappings/{mapping_id}/")
        self.assertEqual(self.client.delete(f"/api/patients/{self.patient.id}/").status_code, 204)

    def test_cannot_touch_another_users_patient(self):
        mapping_id = self.client.post("/api/mappings/", self.data).data["id"]
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.post("/api/mappings/", self.data).status_code, 400)
        self.assertEqual(self.client.get(f"/api/mappings/{self.patient.id}/").status_code, 404)
        self.assertEqual(self.client.delete(f"/api/mappings/{mapping_id}/").status_code, 404)

    def test_unknown_doctor_is_rejected(self):
        response = self.client.post(
            "/api/mappings/", {"patient": self.patient.id, "doctor": 9999}
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("doctor", response.data)

    def test_login_required(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get("/api/mappings/").status_code, 401)
        self.assertEqual(self.client.get(f"/api/mappings/{self.patient.id}/").status_code, 401)
