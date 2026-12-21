from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from django.db import IntegrityError, close_old_connections, connection
from rest_framework.test import APIClient

from accounts.models import User
from common.constants import UserRole
from complaints.models import Complaint
from hostels.models import Hostel
from rooms.models import Room, RoomAllocation


pytestmark = pytest.mark.django_db


def test_admin_can_create_and_update_hostels(api_client, admin):
    api_client.force_authenticate(user=admin)
    created = api_client.post(
        "/api/hostels/",
        {
            "name": "East Residence",
            "address": "East Road",
            "capacity": 12,
            "is_active": True,
        },
        format="json",
    )

    assert created.status_code == 201
    hostel_id = created.data["id"]
    detail = api_client.get(f"/api/hostels/{hostel_id}/")
    update = api_client.patch(
        f"/api/hostels/{hostel_id}/",
        {"name": "East Residence Updated"},
        format="json",
    )

    assert detail.status_code == 200
    assert detail.data["name"] == "East Residence"
    assert update.status_code == 200
    assert update.data["name"] == "East Residence Updated"
    assert Hostel.objects.filter(pk=hostel_id).exists()


def test_hostel_list_uses_stable_ordering(api_client, admin, hostel, other_hostel):
    api_client.force_authenticate(user=admin)

    response = api_client.get("/api/hostels/")
    returned_ids = [item["id"] for item in response.data["results"]]

    assert response.status_code == 200
    assert returned_ids == sorted(returned_ids)


def test_admin_can_delete_hostels(api_client, admin, hostel):
    api_client.force_authenticate(user=admin)

    response = api_client.delete(f"/api/hostels/{hostel.id}/")

    assert response.status_code == 204
    assert not Hostel.objects.filter(pk=hostel.id).exists()


def test_room_capacity_must_be_positive(api_client, admin, hostel):
    api_client.force_authenticate(user=admin)

    response = api_client.post(
        "/api/rooms/",
        {
            "hostel": hostel.id,
            "room_number": "102",
            "capacity": 0,
            "is_active": True,
        },
        format="json",
    )

    assert response.status_code == 400
    assert "capacity" in response.data


def test_duplicate_room_numbers_are_rejected(api_client, admin, hostel, room):
    api_client.force_authenticate(user=admin)

    response = api_client.post(
        "/api/rooms/",
        {
            "hostel": hostel.id,
            "room_number": room.room_number,
            "capacity": 2,
            "is_active": True,
        },
        format="json",
    )

    assert response.status_code == 400
    assert "non_field_errors" in response.data
    assert "unique set" in str(response.data).lower()


def test_seeded_student_creation_sets_student_role(api_client, admin):
    api_client.force_authenticate(user=admin)

    response = api_client.post(
        "/api/auth/create-student/",
        {
            "email": "created.student@example.test",
            "full_name": "Created Student",
            "password": "CreatedPass123!",
            "role": "ADMIN",
        },
        format="json",
    )

    created_user = User.objects.get(email="created.student@example.test")
    assert response.status_code == 201
    assert created_user.role == UserRole.STUDENT
    assert created_user.check_password("CreatedPass123!")


def test_student_cannot_read_another_students_complaint(
    api_client, other_student, complaint
):
    api_client.force_authenticate(user=other_student)

    response = api_client.get(f"/api/complaints/{complaint.id}/")

    assert response.status_code == 404


def test_student_complaint_list_only_contains_its_own_complaints(
    api_client, student, other_student, complaint, other_hostel
):
    other_complaint = Complaint.objects.create(
        title="Other student's issue",
        description="Private complaint.",
        student=other_student,
        hostel=other_hostel,
    )
    api_client.force_authenticate(user=student)

    response = api_client.get("/api/complaints/")

    returned_ids = {item["id"] for item in response.data["results"]}
    assert response.status_code == 200
    assert complaint.id in returned_ids
    assert other_complaint.id not in returned_ids


def test_student_cannot_modify_another_students_complaint(
    api_client, other_student, complaint
):
    api_client.force_authenticate(user=other_student)

    response = api_client.patch(
        f"/api/complaints/{complaint.id}/",
        {"status": "RESOLVED"},
        format="json",
    )

    assert response.status_code == 403
    complaint.refresh_from_db()
    assert complaint.status == Complaint.STATUS_OPEN


def test_warden_cannot_view_rooms_from_another_hostel(
    api_client, assigned_warden, other_room
):
    api_client.force_authenticate(user=assigned_warden)

    response = api_client.get(f"/api/rooms/{other_room.id}/")

    assert response.status_code == 404


def test_invalid_student_creation_returns_field_errors(api_client, admin):
    api_client.force_authenticate(user=admin)

    response = api_client.post(
        "/api/auth/create-student/",
        {"email": "not-an-email", "full_name": "Invalid", "password": "short"},
        format="json",
    )

    assert response.status_code == 400
    assert "email" in response.data
    assert "password" in response.data


def test_hostel_capacity_must_be_positive(api_client, admin):
    api_client.force_authenticate(user=admin)

    response = api_client.post(
        "/api/hostels/",
        {
            "name": "Invalid Hostel",
            "address": "Invalid address",
            "capacity": 0,
            "is_active": True,
        },
        format="json",
    )

    assert response.status_code == 400
    assert "capacity" in response.data


def test_admin_can_create_allocation_and_prevent_second_allocation(
    api_client, admin, student, other_student, room
):
    api_client.force_authenticate(user=admin)
    first = api_client.post(
        "/api/rooms/allocate/",
        {"student": student.id, "room": room.id},
        format="json",
    )
    second = api_client.post(
        "/api/rooms/allocate/",
        {"student": student.id, "room": room.id},
        format="json",
    )

    assert first.status_code == 201
    assert second.status_code == 400
    assert "already exists" in str(second.data).lower()
    assert RoomAllocation.objects.filter(student=student).count() == 1


def test_allocating_to_full_room_fails_with_reason(
    api_client, admin, student, other_student, room
):
    room.capacity = 1
    room.save(update_fields=["capacity"])
    RoomAllocation.objects.create(student=student, room=room)
    api_client.force_authenticate(user=admin)

    response = api_client.post(
        "/api/rooms/allocate/",
        {"student": other_student.id, "room": room.id},
        format="json",
    )

    assert response.status_code == 400
    assert "full" in str(response.data).lower()
    assert RoomAllocation.objects.filter(room=room).count() == 1


def test_deallocation_frees_the_bed(api_client, admin, allocation, other_student, room, student):
    api_client.force_authenticate(user=admin)
    vacated = api_client.post(f"/api/rooms/vacate/{student.id}/")

    assert vacated.status_code == 200
    assert not RoomAllocation.objects.filter(student=student).exists()

    allocated = api_client.post(
        "/api/rooms/allocate/",
        {"student": other_student.id, "room": room.id},
        format="json",
    )
    assert allocated.status_code == 201


def test_room_capacity_constraint_rejects_zero(db, hostel):
    with pytest.raises(IntegrityError):
        Room.objects.create(hostel=hostel, room_number="zero", capacity=0)


def test_hostel_capacity_constraint_rejects_zero(db, admin):
    with pytest.raises(IntegrityError):
        Hostel.objects.create(
            name="Zero Capacity Hostel",
            address="Nowhere",
            capacity=0,
            created_by=admin,
        )


@pytest.mark.django_db(transaction=True)
def test_concurrent_allocations_cannot_take_the_last_bed(admin, hostel, db):
    if connection.vendor != "postgresql":
        pytest.skip("SQLite does not support row-level select_for_update locks")

    room = Room.objects.create(hostel=hostel, room_number="last-bed", capacity=1)
    students = [
        User.objects.create_user(
            email=f"concurrent-{index}@example.test",
            password="StudentPass123!",
            full_name=f"Concurrent Student {index}",
            role=UserRole.STUDENT,
        )
        for index in range(2)
    ]
    barrier = Barrier(2)

    def allocate(student_id):
        close_old_connections()
        client = APIClient()
        client.force_authenticate(user=admin)
        barrier.wait(timeout=10)
        try:
            response = client.post(
                "/api/rooms/allocate/",
                {"student": student_id, "room": room.id},
                format="json",
            )
            return response.status_code
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(allocate, [student.id for student in students]))

    assert sorted(results) == [201, 400]
    assert RoomAllocation.objects.filter(room=room).count() == 1
