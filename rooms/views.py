from django.shortcuts import render
from rest_framework.viewsets import ModelViewSet
from common.permissions import IsAdminOrWarden
from .models import Room
from .serializers import RoomSerializer

from rest_framework.views import APIView
from rest_framework import status
from django.db import transaction
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from .models import RoomAllocation
from .serializers import RoomAllocationSerializer


# Create your views here.
class RoomViewSet(ModelViewSet):
    queryset = Room.objects.select_related("hostel")
    serializer_class = RoomSerializer
    permission_classes = [IsAdminOrWarden]

    def get_queryset(self):
        queryset = super().get_queryset()
        if getattr(self.request.user, "role", None) == "WARDEN":
            warden_hostel = getattr(self.request.user, "warden_hostel", None)
            if warden_hostel is None:
                return queryset.none()
            queryset = queryset.filter(hostel=warden_hostel.hostel)
        hostel_id = self.request.query_params.get("hostel")
        if hostel_id:
            queryset = queryset.filter(hostel_id=hostel_id)
        return queryset

    def perform_create(self, serializer):
        if getattr(self.request.user, "role", None) == "WARDEN":
            warden_hostel = getattr(self.request.user, "warden_hostel", None)
            if warden_hostel is None or serializer.validated_data["hostel"] != warden_hostel.hostel:
                raise PermissionDenied("You can only manage rooms in your assigned hostel")
        serializer.save()

    def perform_update(self, serializer):
        if getattr(self.request.user, "role", None) == "WARDEN":
            warden_hostel = getattr(self.request.user, "warden_hostel", None)
            if warden_hostel is None or serializer.validated_data.get("hostel", serializer.instance.hostel) != warden_hostel.hostel:
                raise PermissionDenied("You can only manage rooms in your assigned hostel")
        serializer.save()


class AllocateStudentAPIView(APIView):
    permission_classes = [IsAdminOrWarden]

    @transaction.atomic
    def post(self, request):
        serializer = RoomAllocationSerializer(data=request.data)
        if serializer.is_valid():
            allocation = serializer.save()
            return Response(
                {
                    "message": "Student allocated successfully",
                    "student": allocation.student.email,
                    "room": allocation.room.room_number,
                },
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class VacateStudentAPIView(APIView):
    permission_classes = [IsAdminOrWarden]

    def post(self, request, student_id):
        try:
            allocation = RoomAllocation.objects.get(student_id=student_id)
            if getattr(request.user, "role", None) == "WARDEN":
                warden_hostel = getattr(request.user, "warden_hostel", None)
                if warden_hostel is None or allocation.room.hostel != warden_hostel.hostel:
                    raise PermissionDenied("You can only vacate students in your assigned hostel")
            allocation.delete()
            return Response(
                {"message": "Student vacated successfully"},
                status=status.HTTP_200_OK
            )
        except RoomAllocation.DoesNotExist:
            return Response(
                {"detail": "Student is not allocated to any room"},
                status=status.HTTP_400_BAD_REQUEST
            )


def get_warden_hostel(user):
    return user.warden_hostel.hostel


def get_queryset(self):
    qs = super().get_queryset()

    if self.request.user.role == "WARDEN":
        qs = qs.filter(hostel=get_warden_hostel(self.request.user))

    return qs
