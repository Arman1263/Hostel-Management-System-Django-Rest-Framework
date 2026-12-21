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

    def test_student_cannot_update_or_delete_complaint(self):
        self.client.force_authenticate(user=self.student)
        update_response = self.client.patch(
            f"/api/complaints/{self.complaint.id}/",
            {"status": "RESOLVED"},
        )
        delete_response = self.client.delete(
            f"/api/complaints/{self.complaint.id}/"
        )
        self.assertEqual(update_response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(delete_response.status_code, status.HTTP_403_FORBIDDEN)

    def test_warden_cannot_update_complaint_outside_assigned_hostel(self):
        other_hostel = Hostel.objects.create(
            name="Other Complaint Hostel",
            address="Other Address",
            capacity=10,
            created_by=self.admin,
        )
        other_complaint = Complaint.objects.create(
            title="Other complaint",
            description="Other description",
            student=self.student,
            hostel=other_hostel,
        )
        self.client.force_authenticate(user=self.warden)
        response = self.client.patch(
            f"/api/complaints/{other_complaint.id}/",
            {"status": "RESOLVED"},
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
