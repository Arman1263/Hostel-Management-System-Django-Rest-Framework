import pytest

from accounts.models import User


pytestmark = pytest.mark.django_db

ROLE_DENIED = {
    "warden": 403,
    "student": 403,
    "anonymous": 401,
}


@pytest.mark.parametrize("role,expected", [("admin", 200), *ROLE_DENIED.items()])
def test_admin_test_endpoint_is_admin_only(role_clients, role, expected):
    response = role_clients[role].get("/api/auth/admin-test/")

    assert response.status_code == expected


@pytest.mark.parametrize(
    "role,expected",
    [("admin", 201), *ROLE_DENIED.items()],
)
@pytest.mark.parametrize(
    "endpoint,role_value",
    [
        ("/api/auth/create-student/", "STUDENT"),
        ("/api/auth/create-warden/", "WARDEN"),
    ],
)
def test_only_admin_can_create_role_accounts(
    role_clients, endpoint, role_value, role, expected
):
    response = role_clients[role].post(
        endpoint,
        {
            "email": f"new-{role_value.lower()}@example.test",
            "full_name": "New Account",
            "password": "NewPass123!",
        },
        format="json",
    )

    assert response.status_code == expected


@pytest.mark.parametrize(
    "role,expected",
    [("admin", 201), *ROLE_DENIED.items()],
)
def test_only_admin_can_assign_wardens(
    role_clients, role, expected, other_hostel
):
    unassigned_warden = User.objects.create_user(
        email="new.warden@example.test",
        password="WardenPass123!",
        full_name="New Warden",
        role="WARDEN",
    )
    response = role_clients[role].post(
        "/api/hostels/assign-warden/",
        {"warden": unassigned_warden.id, "hostel": other_hostel.id},
        format="json",
    )

    assert response.status_code == expected


HOSTEL_METHODS = [
    ("get", "/api/hostels/", None, 200),
    (
        "post",
        "/api/hostels/",
        {
            "name": "New Hostel",
            "address": "New address",
            "capacity": 10,
            "is_active": True,
        },
        201,
    ),
    ("get", "/api/hostels/{id}/", None, 200),
    ("patch", "/api/hostels/{id}/", {"name": "Updated Hostel"}, 200),
    ("delete", "/api/hostels/{id}/", None, 204),
]


@pytest.mark.parametrize("method,path,data,admin_status", HOSTEL_METHODS)
@pytest.mark.parametrize("role", ["admin", "warden", "student", "anonymous"])
def test_hostel_endpoints_are_admin_only(
    role_clients, role, method, path, data, admin_status, hostel
):
    url = path.format(id=hostel.id)
    response = getattr(role_clients[role], method)(
        url,
        data,
        format="json",
    ) if data is not None else getattr(role_clients[role], method)(url)

    assert response.status_code == (
        admin_status if role == "admin" else ROLE_DENIED[role]
    )


ROOM_METHODS = [
    ("get", "/api/rooms/", None, 200),
    (
        "post",
        "/api/rooms/",
        {
            "hostel": "hostel_id",
            "room_number": "102",
            "capacity": 2,
            "is_active": True,
        },
        201,
    ),
    ("get", "/api/rooms/{id}/", None, 200),
    ("patch", "/api/rooms/{id}/", {"room_number": "Updated"}, 200),
    ("delete", "/api/rooms/{id}/", None, 204),
]


@pytest.mark.parametrize("method,path,data,allowed_status", ROOM_METHODS)
@pytest.mark.parametrize("role", ["admin", "warden", "student", "anonymous"])
def test_room_endpoints_allow_admin_and_assigned_warden(
    role_clients, role, method, path, data, allowed_status, room, hostel
):
    url = path.format(id=room.id)
    payload = (
        {key: (hostel.id if value == "hostel_id" else value) for key, value in data.items()}
        if data is not None
        else None
    )
    response = getattr(role_clients[role], method)(
        url,
        payload,
        format="json",
    ) if payload is not None else getattr(role_clients[role], method)(url)

    assert response.status_code == (
        allowed_status if role in {"admin", "warden"} else ROLE_DENIED[role]
    )


@pytest.mark.parametrize(
    "role,expected",
    [("admin", 201), ("warden", 201), ("student", 403), ("anonymous", 401)],
)
def test_only_admin_or_warden_can_allocate_students(
    role_clients, role, expected, other_student, room
):
    response = role_clients[role].post(
        "/api/rooms/allocate/",
        {"student": other_student.id, "room": room.id},
        format="json",
    )

    assert response.status_code == expected


@pytest.mark.parametrize(
    "role,expected",
    [("admin", 200), ("warden", 200), ("student", 403), ("anonymous", 401)],
)
def test_only_admin_or_warden_can_vacate_students(
    role_clients, role, expected, allocation, student
):
    response = role_clients[role].post(f"/api/rooms/vacate/{student.id}/")

    assert response.status_code == expected


@pytest.mark.parametrize("role,expected", [("admin", 200), ("warden", 200), ("student", 200), ("anonymous", 401)])
def test_complaint_list_requires_authentication_and_is_role_scoped(
    role_clients, role, expected, complaint
):
    response = role_clients[role].get("/api/complaints/")

    assert response.status_code == expected


@pytest.mark.parametrize(
    "role,expected",
    [("admin", 200), ("warden", 200), ("student", 200), ("anonymous", 401)],
)
def test_complaint_detail_requires_authentication(
    role_clients, role, expected, complaint
):
    response = role_clients[role].get(f"/api/complaints/{complaint.id}/")

    assert response.status_code == expected


@pytest.mark.parametrize(
    "role,expected",
    [("admin", 403), ("warden", 403), ("student", 201), ("anonymous", 401)],
)
def test_only_students_can_create_complaints(
    role_clients, role, expected, complaint
):
    response = role_clients[role].post(
        "/api/complaints/",
        {"title": "New issue", "description": "There is a problem."},
        format="json",
    )

    assert response.status_code == expected


@pytest.mark.parametrize(
    "role,expected",
    [("admin", 200), ("warden", 200), ("student", 403), ("anonymous", 401)],
)
def test_complaint_updates_are_limited_to_admin_and_warden(
    role_clients, role, expected, complaint
):
    response = role_clients[role].patch(
        f"/api/complaints/{complaint.id}/",
        {"status": "RESOLVED"},
        format="json",
    )

    assert response.status_code == expected


@pytest.mark.parametrize(
    "role,expected",
    [("admin", 204), ("warden", 204), ("student", 403), ("anonymous", 401)],
)
def test_complaint_deletion_is_limited_to_admin_and_warden(
    role_clients, role, expected, complaint
):
    response = role_clients[role].delete(f"/api/complaints/{complaint.id}/")

    assert response.status_code == expected
