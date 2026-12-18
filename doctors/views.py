from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from config.permissions import IsCreatorOrReadOnly

from .models import Doctor
from .serializers import DoctorSerializer


class DoctorViewSet(viewsets.ModelViewSet):
    serializer_class = DoctorSerializer
    permission_classes = [IsAuthenticated, IsCreatorOrReadOnly]

    def get_queryset(self):
        queryset = Doctor.objects.all()
        specialization = self.request.query_params.get("specialization")
        if specialization:
            queryset = queryset.filter(specialization__icontains=specialization)
        return queryset

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
