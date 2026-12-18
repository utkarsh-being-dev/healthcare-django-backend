from rest_framework import serializers
from rest_framework.validators import UniqueTogetherValidator

from doctors.serializers import DoctorSerializer
from patients.models import Patient

from .models import PatientDoctorMapping


class OwnPatientField(serializers.PrimaryKeyRelatedField):
    def get_queryset(self):
        return Patient.objects.filter(created_by=self.context["request"].user)


class MappingSerializer(serializers.ModelSerializer):
    patient = OwnPatientField()
    patient_name = serializers.CharField(source="patient.name", read_only=True)
    doctor_name = serializers.CharField(source="doctor.name", read_only=True)

    class Meta:
        model = PatientDoctorMapping
        fields = ["id", "patient", "patient_name", "doctor", "doctor_name", "assigned_at"]
        read_only_fields = ["assigned_at"]
        validators = [
            UniqueTogetherValidator(
                queryset=PatientDoctorMapping.objects.all(),
                fields=["patient", "doctor"],
                message="This doctor is already assigned to this patient.",
            )
        ]


class AssignedDoctorSerializer(serializers.ModelSerializer):
    mapping_id = serializers.IntegerField(source="id", read_only=True)
    doctor = DoctorSerializer(read_only=True)

    class Meta:
        model = PatientDoctorMapping
        fields = ["mapping_id", "doctor", "assigned_at"]
