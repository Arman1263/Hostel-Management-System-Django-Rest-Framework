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
from accounts.models import User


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
        serializer = RoomAllocationSerializer(
            data=request.data,
            context={"request": request},
        )
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        room = Room.objects.select_for_update().select_related("hostel").get(
            pk=serializer.validated_data["room"].pk
        )
        student = User.objects.select_for_update().get(
            pk=serializer.validated_data["student"].pk
        )

        if getattr(request.user, "role", None) == "WARDEN":
            warden_hostel = getattr(request.user, "warden_hostel", None)
            if warden_hostel is None or room.hostel != warden_hostel.hostel:
                raise PermissionDenied(
                    "You can only allocate rooms in your assigned hostel"
                )

        if student.role != "STUDENT":
            return Response(
                {"student": ["Only students can be allocated rooms"]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if RoomAllocation.objects.select_for_update().filter(student=student).exists():
            return Response(
                {"student": ["Student already allocated to a room"]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        occupancy = RoomAllocation.objects.select_for_update().filter(room=room).count()
        if occupancy >= room.capacity:
            return Response(
                {"room": ["Room is already full"]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        allocation = RoomAllocation.objects.create(student=student, room=room)
        return Response(
            {
                "message": "Student allocated successfully",
                "student": allocation.student.email,
                "room": allocation.room.room_number,
            },
            status=status.HTTP_201_CREATED,
        )


class VacateStudentAPIView(APIView):
    permission_classes = [IsAdminOrWarden]

    @transaction.atomic
    def post(self, request, student_id):
        try:
            allocation = (
                RoomAllocation.objects.select_for_update()
                .select_related("room__hostel")
                .get(student_id=student_id)
            )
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
