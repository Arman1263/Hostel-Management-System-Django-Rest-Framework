from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status

from accounts.models import User
from common.constants import UserRole
from hostels.models import Hostel, WardenHostel
from rooms.models import Room, RoomAllocation
from .models import Complaint


class ComplaintApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_superuser(
            email="admin@test.com",
            password="TestPass123!",
            full_name="Test Admin",
        )
        self.student = User.objects.create_user(
            email="student@test.com",
            password="TestPass123!",
            full_name="Test Student",
            role=UserRole.STUDENT,
        )
        self.warden = User.objects.create_user(
            email="warden@test.com",
            password="TestPass123!",
            full_name="Test Warden",
            role=UserRole.WARDEN,
        )
        self.hostel = Hostel.objects.create(
            name="Test Hostel",
            address="Test Address",
            capacity=10,
            created_by=self.admin,
        )
        WardenHostel.objects.create(warden=self.warden, hostel=self.hostel)
        room = Room.objects.create(
            hostel=self.hostel,
            room_number="101",
            capacity=2,
        )
        RoomAllocation.objects.create(student=self.student, room=room)
        self.complaint = Complaint.objects.create(
            title="Test Complaint",
            description="Test description",
            student=self.student,
            hostel=self.hostel,
        )

    def test_login_and_profile(self):
        response = self.client.post(
            "/api/auth/login/",
            {"email": "admin@test.com", "password": "TestPass123!"},
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {response.data['access']}"
        )
        profile = self.client.get("/api/auth/me/")
        self.assertEqual(profile.status_code, status.HTTP_200_OK)
        self.assertEqual(profile.data["role"], UserRole.ADMIN)

    def test_admin_complaints_include_student_email(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.get("/api/complaints/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        item = response.data["results"][0] if "results" in response.data else response.data[0]
        self.assertEqual(item["student_email"], "student@test.com")

    def test_unassigned_warden_can_not_trigger_500(self):
        unassigned = User.objects.create_user(
            email="unassigned@test.com",
            password="TestPass123!",
            full_name="Unassigned Warden",
            role=UserRole.WARDEN,
        )
        self.client.force_authenticate(user=unassigned)
        response = self.client.get("/api/complaints/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 0)
