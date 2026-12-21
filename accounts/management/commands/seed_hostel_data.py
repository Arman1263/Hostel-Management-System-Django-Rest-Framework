from django.core.management.base import BaseCommand

from accounts.models import User
from common.constants import UserRole
from hostels.models import Hostel, WardenHostel
from rooms.models import Room, RoomAllocation


class Command(BaseCommand):
    help = "Create idempotent sample users, hostels, rooms, and a room allocation."

    def handle(self, *args, **options):
        admin, _ = User.objects.get_or_create(
            email="admin@hostel.local",
            defaults={
                "full_name": "System Admin",
                "role": UserRole.ADMIN,
                "is_staff": True,
                "is_superuser": True,
            },
        )
        admin.set_password("AdminPass123!")
        admin.is_staff = True
        admin.is_superuser = True
        admin.role = UserRole.ADMIN
        admin.save()

        warden, _ = User.objects.get_or_create(
            email="warden@hostel.local",
            defaults={"full_name": "Main Warden", "role": UserRole.WARDEN},
        )
        warden.set_password("WardenPass123!")
        warden.role = UserRole.WARDEN
        warden.save()

        student, _ = User.objects.get_or_create(
            email="student@hostel.local",
            defaults={"full_name": "Sample Student", "role": UserRole.STUDENT},
        )
        student.set_password("StudentPass123!")
        student.role = UserRole.STUDENT
        student.save()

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
