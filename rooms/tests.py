from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status

from accounts.models import User
from common.constants import UserRole
from hostels.models import Hostel, WardenHostel
from accounts.models import User
from common.constants import UserRole
from .models import Room, RoomAllocation


class RoomApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_superuser(
            email="room-admin@test.com",
            password="TestPass123!",
            full_name="Room Admin",
        )
        self.warden = User.objects.create_user(
            email="room-warden@test.com",
            password="TestPass123!",
            full_name="Room Warden",
            role=UserRole.WARDEN,
        )
        self.hostel = Hostel.objects.create(
            name="Room Hostel",
            address="Room Address",
            capacity=20,
            created_by=self.admin,
        )
        WardenHostel.objects.create(warden=self.warden, hostel=self.hostel)
        self.visible_room = Room.objects.create(
            hostel=self.hostel,
            room_number="201",
            capacity=2,
        )
        other_hostel = Hostel.objects.create(
            name="Other Hostel",
            address="Other Address",
            capacity=20,
            created_by=self.admin,
        )
        self.hidden_room = Room.objects.create(
            hostel=other_hostel,
            room_number="301",
            capacity=2,
        )

    def test_warden_only_sees_assigned_hostel_rooms(self):
        self.client.force_authenticate(user=self.warden)
        response = self.client.get("/api/rooms/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        ids = {item["id"] for item in response.data["results"]}
        self.assertIn(self.visible_room.id, ids)
        self.assertNotIn(self.hidden_room.id, ids)

    def test_warden_cannot_create_room_in_another_hostel(self):
        other_hostel = Hostel.objects.create(
            name="Forbidden Hostel",
            address="Forbidden Address",
            capacity=10,
            created_by=self.admin,
        )
        self.client.force_authenticate(user=self.warden)
        response = self.client.post(
            "/api/rooms/",
            {
                "hostel": other_hostel.id,
                "room_number": "999",
                "capacity": 2,
                "is_active": True,
            },
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_warden_cannot_allocate_or_vacate_outside_assigned_hostel(self):
        student = User.objects.create_user(
            email="outside-student@test.com",
            password="TestPass123!",
            full_name="Outside Student",
            role=UserRole.STUDENT,
        )
        other_hostel = Hostel.objects.create(
            name="Outside Hostel",
            address="Outside Address",
            capacity=10,
            created_by=self.admin,
        )
        outside_room = Room.objects.create(
            hostel=other_hostel,
            room_number="888",
            capacity=2,
        )
        allocation = RoomAllocation.objects.create(
            student=student,
            room=outside_room,
        )
        self.client.force_authenticate(user=self.warden)
        allocate_response = self.client.post(
            "/api/rooms/allocate/",
            {"student": student.id, "room": outside_room.id},
        )
        vacate_response = self.client.post(
            f"/api/rooms/vacate/{student.id}/"
        )
        self.assertEqual(allocate_response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(vacate_response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(RoomAllocation.objects.filter(id=allocation.id).exists())
