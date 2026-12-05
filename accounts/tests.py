from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status

from accounts.models import User
from common.constants import UserRole


class ProfileApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.student = User.objects.create_user(
            email="profile-student@test.com",
            password="TestPass123!",
            full_name="Profile Student",
            role=UserRole.STUDENT,
        )

    def test_profile_reports_missing_room_allocation(self):
        self.client.force_authenticate(user=self.student)
        response = self.client.get("/api/auth/me/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data["has_room_allocation"])
