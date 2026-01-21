import pytest
from rest_framework.test import APIClient

from my_project.users.constants import AccountStatus
from my_project.users.constants import UserRole
from my_project.users.models import User


pytestmark = pytest.mark.django_db


def get_token(client: APIClient, email: str, password: str) -> str:
    response = client.post("/api/auth/token/", {"email": email, "password": password}, format="json")
    assert response.status_code == 200
    return response.data["access"]


def test_creator_signup_requires_approval():
    client = APIClient()
    payload = {"email": "creator@example.com", "password": "StrongPass123!", "name": "Creator"}
    response = client.post("/api/auth/creator-signup/", payload, format="json")
    assert response.status_code == 201

    user = User.objects.get(email="creator@example.com")
    assert user.role == UserRole.CREATOR
    assert user.status == AccountStatus.PENDING
    assert user.is_active is False


def test_admin_signup_requires_superadmin_approval():
    client = APIClient()
    payload = {"email": "admin@example.com", "password": "StrongPass123!", "name": "Admin"}
    response = client.post("/api/auth/admin-signup/", payload, format="json")
    assert response.status_code == 201

    user = User.objects.get(email="admin@example.com")
    assert user.role == UserRole.ADMIN
    assert user.status == AccountStatus.PENDING
    assert user.is_active is False


def test_jwt_login_requires_active_account():
    User.objects.create_user(
        email="pending@example.com",
        password="StrongPass123!",
        role=UserRole.CREATOR,
    )
    client = APIClient()
    response = client.post(
        "/api/auth/token/",
        {"email": "pending@example.com", "password": "StrongPass123!"},
        format="json",
    )
    assert response.status_code == 400


def test_admin_can_approve_creator():
    admin = User.objects.create_user(
        email="admin2@example.com",
        password="StrongPass123!",
        role=UserRole.ADMIN,
        status=AccountStatus.ACTIVE,
        is_active=True,
    )
    creator = User.objects.create_user(
        email="creator2@example.com",
        password="StrongPass123!",
        role=UserRole.CREATOR,
    )

    client = APIClient()
    token = get_token(client, admin.email, "StrongPass123!")
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    response = client.post(f"/api/admin/users/{creator.id}/approve/")
    assert response.status_code == 200

    creator.refresh_from_db()
    assert creator.status == AccountStatus.ACTIVE
    assert creator.is_active is True
    assert creator.approved_by is not None
