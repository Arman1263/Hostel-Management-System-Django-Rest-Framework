import pytest
from rest_framework.test import APIClient

from accounts.models import User
from common.constants import UserRole
from hostels.models import Hostel, WardenHostel
from rooms.models import Room, RoomAllocation
from complaints.models import Complaint


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture(autouse=True)
def fast_test_password_hashing(settings):
    settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]


@pytest.fixture
def admin(db):
    return User.objects.create_superuser(
        email="admin@example.test",
        password="AdminPass123!",
        full_name="Test Admin",
    )


@pytest.fixture
def warden(db):
    return User.objects.create_user(
        email="warden@example.test",
        password="WardenPass123!",
        full_name="Test Warden",
        role=UserRole.WARDEN,
    )


@pytest.fixture
def student(db):
    return User.objects.create_user(
        email="student@example.test",
        password="StudentPass123!",
        full_name="Test Student",
        role=UserRole.STUDENT,
    )


@pytest.fixture
def other_student(db):
    return User.objects.create_user(
        email="other.student@example.test",
        password="StudentPass123!",
        full_name="Other Student",
        role=UserRole.STUDENT,
    )


@pytest.fixture
def hostel(db, admin):
    return Hostel.objects.create(
        name="North House",
        address="1 Test Road",
        capacity=20,
        created_by=admin,
    )


@pytest.fixture
def other_hostel(db, admin):
    return Hostel.objects.create(
        name="South House",
        address="2 Test Road",
        capacity=20,
        created_by=admin,
    )


@pytest.fixture
def assigned_warden(warden, hostel):
    WardenHostel.objects.create(warden=warden, hostel=hostel)
    return warden


@pytest.fixture
def room(db, hostel):
    return Room.objects.create(hostel=hostel, room_number="101", capacity=2)


@pytest.fixture
def other_room(db, other_hostel):
    return Room.objects.create(hostel=other_hostel, room_number="201", capacity=2)


@pytest.fixture
def allocation(db, student, room):
    return RoomAllocation.objects.create(student=student, room=room)


@pytest.fixture
def complaint(db, allocation, student, hostel):
    return Complaint.objects.create(
        title="Broken window",
        description="The window latch is broken.",
        student=student,
        hostel=hostel,
    )


@pytest.fixture
def client_for():
    def make_client(user=None):
        client = APIClient()
        if user is not None:
            client.force_authenticate(user=user)
        return client

    return make_client


@pytest.fixture
def role_clients(api_client, admin, assigned_warden, student):
    clients = {
        "admin": APIClient(),
        "warden": APIClient(),
        "student": APIClient(),
        "anonymous": APIClient(),
    }
    clients["admin"].force_authenticate(user=admin)
    clients["warden"].force_authenticate(user=assigned_warden)
    clients["student"].force_authenticate(user=student)
    return clients
