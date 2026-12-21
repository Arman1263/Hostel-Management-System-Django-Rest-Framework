from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied
from common.constants import UserRole
from common.permissions import IsAdminOrWarden, IsStudent
from .models import Complaint
from .serializers import (
    ComplaintSerializer,
    ComplaintCreateSerializer,
    ComplaintStatusSerializer,
)


class ComplaintViewSet(ModelViewSet):
    queryset = Complaint.objects.select_related("student", "hostel")
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action == "create":
            return ComplaintCreateSerializer
        if self.action in {"update", "partial_update"}:
            return ComplaintStatusSerializer
        return ComplaintSerializer

    def get_permissions(self):
        if self.action == "create":
            return [IsStudent()]
        if self.action in {"update", "partial_update"}:
            return [IsAdminOrWarden()]
        if self.action == "destroy":
            return [IsAdminOrWarden()]
        return [IsAuthenticated()]


    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()

        if user.role == UserRole.ADMIN:
            return qs

        if user.role == UserRole.STUDENT:
            return qs.filter(student=user)

        if user.role == UserRole.WARDEN:
            if not hasattr(user, "warden_hostel"):
                return qs.none()
            return qs.filter(hostel=user.warden_hostel.hostel)

        return qs.none()

    def perform_update(self, serializer):
        user = self.request.user
        if user.role not in [UserRole.WARDEN, UserRole.ADMIN]:
            raise PermissionDenied("You cannot update complaints")
        serializer.save()
