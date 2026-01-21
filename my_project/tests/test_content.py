import pytest
from rest_framework.test import APIClient

from my_project.contentapp.models import AgeGroup
from my_project.contentapp.models import Category
from my_project.contentapp.models import Content
from my_project.contentapp.models import ContentStatus
from my_project.users.constants import AccountStatus
from my_project.users.constants import UserRole
from my_project.users.models import User


pytestmark = pytest.mark.django_db


def get_token(client: APIClient, email: str, password: str) -> str:
    response = client.post("/api/auth/token/", {"email": email, "password": password}, format="json")
    assert response.status_code == 200
    return response.data["access"]


def setup_content_refs():
    category = Category.objects.create(name="Games", description="Games")
    age_group = AgeGroup.objects.create(name="6-8", min_age=6, max_age=8)
    return category, age_group


def test_creator_can_create_content_and_list_own():
    creator = User.objects.create_user(
        email="creator@example.com",
        password="StrongPass123!",
        role=UserRole.CREATOR,
        status=AccountStatus.ACTIVE,
        is_active=True,
    )
    category, age_group = setup_content_refs()

    client = APIClient()
    token = get_token(client, creator.email, "StrongPass123!")
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    response = client.post(
        "/api/content/",
        {
            "title": "My Story",
            "type": "story",
            "category": category.id,
            "age_group": age_group.id,
        },
        format="json",
    )
    assert response.status_code == 201

    list_response = client.get("/api/content/")
    assert list_response.status_code == 200
    assert len(list_response.data) == 1


def test_admin_can_approve_content():
    admin = User.objects.create_user(
        email="admin@example.com",
        password="StrongPass123!",
        role=UserRole.ADMIN,
        status=AccountStatus.ACTIVE,
        is_active=True,
    )
    creator = User.objects.create_user(
        email="creator2@example.com",
        password="StrongPass123!",
        role=UserRole.CREATOR,
        status=AccountStatus.ACTIVE,
        is_active=True,
    )
    category, age_group = setup_content_refs()
    content = Content.objects.create(
        title="Moderate Me",
        type="video",
        category=category,
        age_group=age_group,
        creator=creator,
    )

    client = APIClient()
    token = get_token(client, admin.email, "StrongPass123!")
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    response = client.post(f"/api/admin/content-review/{content.id}/approve/")
    assert response.status_code == 200

    content.refresh_from_db()
    assert content.status == ContentStatus.APPROVED


def test_creator_cannot_access_admin_review_queue():
    creator = User.objects.create_user(
        email="creator3@example.com",
        password="StrongPass123!",
        role=UserRole.CREATOR,
        status=AccountStatus.ACTIVE,
        is_active=True,
    )
    client = APIClient()
    token = get_token(client, creator.email, "StrongPass123!")
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    response = client.get("/api/admin/content-review/")
    assert response.status_code == 403
