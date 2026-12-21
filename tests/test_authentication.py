from datetime import timedelta

import pytest
from django.core.management import call_command
from rest_framework_simplejwt.tokens import AccessToken

from accounts.models import User
from common.constants import UserRole


pytestmark = pytest.mark.django_db


def test_login_returns_access_and_refresh_tokens(api_client, student):
    response = api_client.post(
        "/api/auth/login/",
        {"email": student.email, "password": "StudentPass123!"},
        format="json",
    )

    assert response.status_code == 200
    assert response.data["access"]
    assert response.data["refresh"]


def test_login_rejects_wrong_password(api_client, student):
    response = api_client.post(
        "/api/auth/login/",
        {"email": student.email, "password": "wrong-password"},
        format="json",
    )

    assert response.status_code == 401


def test_refresh_returns_a_new_access_token(api_client, student):
    login = api_client.post(
        "/api/auth/login/",
        {"email": student.email, "password": "StudentPass123!"},
        format="json",
    )

    response = api_client.post(
        "/api/auth/refresh/",
        {"refresh": login.data["refresh"]},
        format="json",
    )

    assert response.status_code == 200
    assert response.data["access"]
    assert response.data["refresh"] != login.data["refresh"]


def test_refresh_rejects_invalid_token(api_client):
    response = api_client.post(
        "/api/auth/refresh/",
        {"refresh": "not-a-token"},
        format="json",
    )

    assert response.status_code == 401


def test_logout_blacklists_the_refresh_token(api_client, student):
    login = api_client.post(
        "/api/auth/login/",
        {"email": student.email, "password": "StudentPass123!"},
        format="json",
    )

    logout = api_client.post(
        "/api/auth/logout/",
        {"refresh": login.data["refresh"]},
        format="json",
    )
    refresh = api_client.post(
        "/api/auth/refresh/",
        {"refresh": login.data["refresh"]},
        format="json",
    )

    assert logout.status_code == 200
    assert refresh.status_code == 401


def test_expired_access_token_is_rejected(api_client, student):
    token = AccessToken.for_user(student)
    token.set_exp(lifetime=timedelta(seconds=-1))
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    response = api_client.get("/api/auth/me/")

    assert response.status_code == 401


def test_malformed_access_token_is_rejected(api_client):
    api_client.credentials(HTTP_AUTHORIZATION="Bearer invalid-token")

    response = api_client.get("/api/auth/me/")

    assert response.status_code == 401


def test_protected_profile_requires_authentication(api_client):
    response = api_client.get("/api/auth/me/")

    assert response.status_code == 401


def test_health_endpoint_is_public(api_client):
    response = api_client.get("/api/health/")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_seed_command_is_idempotent(db):
    call_command("seed_hostel_data")
    call_command("seed_hostel_data")

    assert User.objects.filter(email="admin@hostel.local").count() == 1
    assert User.objects.filter(email="warden@hostel.local").count() == 1
    assert User.objects.filter(email="student@hostel.local").count() == 1


@pytest.mark.parametrize(
    "role",
    [UserRole.ADMIN, UserRole.WARDEN, UserRole.STUDENT],
)
def test_each_role_can_read_its_own_profile(api_client, db, role):
    user = User.objects.create_user(
        email=f"{role.lower()}@example.test",
        password="TestPass123!",
        full_name=f"Test {role.title()}",
        role=role,
    )
    api_client.force_authenticate(user=user)

    response = api_client.get("/api/auth/me/")

    assert response.status_code == 200
    assert response.data["email"] == user.email
    assert response.data["role"] == role
