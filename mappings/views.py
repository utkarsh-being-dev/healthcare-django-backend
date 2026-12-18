from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from patients.models import Patient

from .models import PatientDoctorMapping
from .serializers import AssignedDoctorSerializer, MappingSerializer


def mappings_for(user):
    return PatientDoctorMapping.objects.filter(patient__created_by=user).select_related(
        "patient", "doctor"
    )


class MappingListCreateView(generics.ListCreateAPIView):
    serializer_class = MappingSerializer

    def get_queryset(self):
        return mappings_for(self.request.user)


class MappingDetailView(APIView):
    """
    The assignment uses the same URL shape for two different ids:
    GET    /api/mappings/<patient_id>/  lists a patient's doctors
    DELETE /api/mappings/<mapping_id>/  removes one assignment
    """

    def get(self, request, pk):
        patient = get_object_or_404(Patient, pk=pk, created_by=request.user)
        mappings = mappings_for(request.user).filter(patient=patient)
        return Response(AssignedDoctorSerializer(mappings, many=True).data)

    def delete(self, request, pk):
        mapping = get_object_or_404(mappings_for(request.user), pk=pk)
        mapping.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
