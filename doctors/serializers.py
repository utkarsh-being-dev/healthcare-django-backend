from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from config.validators import phone_validator

from .models import Doctor


class DoctorSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(
        validators=[
            UniqueValidator(
                queryset=Doctor.objects.all(),
                lookup="iexact",
                message="A doctor with this email already exists.",
            )
        ]
    )
    phone = serializers.CharField(required=False, allow_blank=True, validators=[phone_validator])

    class Meta:
        model = Doctor
        fields = [
            "id",
            "name",
            "specialization",
            "email",
            "phone",
            "experience_years",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["created_at", "updated_at"]
