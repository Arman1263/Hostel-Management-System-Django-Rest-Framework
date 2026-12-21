import os

from django.core.management.base import BaseCommand

from accounts.models import User
from common.constants import UserRole
from hostels.models import Hostel, WardenHostel
from rooms.models import Room, RoomAllocation


class Command(BaseCommand):
    help = "Create idempotent sample users, hostels, rooms, and a room allocation."

    def handle(self, *args, **options):
        admin = self._seed_user(
            email=os.getenv("SEED_ADMIN_EMAIL", "admin@hostel.local"),
            full_name="System Admin",
            role=UserRole.ADMIN,
            password_env="SEED_ADMIN_PASSWORD",
            is_staff=True,
            is_superuser=True,
        )
        warden = self._seed_user(
            email="warden@hostel.local",
            full_name="Main Warden",
            role=UserRole.WARDEN,
            password_env="SEED_WARDEN_PASSWORD",
        )
        student = self._seed_user(
            email="student@hostel.local",
            full_name="Sample Student",
            role=UserRole.STUDENT,
            password_env="SEED_STUDENT_PASSWORD",
        )

        hostel, _ = Hostel.objects.get_or_create(
            name="North Residence",
            defaults={
                "address": "1 Campus Road",
                "capacity": 40,
                "created_by": admin,
            },
        )
        WardenHostel.objects.get_or_create(warden=warden, defaults={"hostel": hostel})

        room, _ = Room.objects.get_or_create(
            hostel=hostel,
            room_number="101",
            defaults={"capacity": 2},
        )
        RoomAllocation.objects.get_or_create(student=student, defaults={"room": room})

        self.stdout.write(self.style.SUCCESS("Seed data is ready"))

    @staticmethod
    def _seed_user(email, full_name, role, password_env, **flags):
        user, created = User.objects.get_or_create(
            email=email,
            defaults={"full_name": full_name, "role": role, **flags},
        )
        password = os.getenv(password_env)
        if password:
            user.set_password(password)
        elif created:
            user.set_unusable_password()
        user.role = role
        for flag, value in flags.items():
            setattr(user, flag, value)
        user.save()
        return user
