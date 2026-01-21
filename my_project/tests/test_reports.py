import pytest
from rest_framework.test import APIClient

from my_project.contentapp.models import AgeGroup
from my_project.contentapp.models import Category
from my_project.contentapp.models import Content
from my_project.reporting.models import Report
from my_project.reporting.models import ReportStatus
from my_project.users.constants import AccountStatus
from my_project.users.constants import UserRole
from my_project.users.models import User


pytestmark = pytest.mark.django_db


def get_token(client: APIClient, email: str, password: str) -> str:
    response = client.post("/api/auth/token/", {"email": email, "password": password}, format="json")
    assert response.status_code == 200
    return response.data["access"]


def setup_content():
    category = Category.objects.create(name="Stories", description="Stories")
    age_group = AgeGroup.objects.create(name="9-12", min_age=9, max_age=12)
    creator = User.objects.create_user(
        email="creator@example.com",
        password="StrongPass123!",
        role=UserRole.CREATOR,
        status=AccountStatus.ACTIVE,
        is_active=True,
    )
    return Content.objects.create(
        title="Reported",
        type="story",
        category=category,
        age_group=age_group,
        creator=creator,
    )


def test_user_can_report_content_and_admin_resolve():
    reporter = User.objects.create_user(
        email="reporter@example.com",
        password="StrongPass123!",
        role=UserRole.CREATOR,
        status=AccountStatus.ACTIVE,
        is_active=True,
    )
    admin = User.objects.create_user(
        email="admin@example.com",
        password="StrongPass123!",
        role=UserRole.ADMIN,
        status=AccountStatus.ACTIVE,
        is_active=True,
    )
    content = setup_content()

    client = APIClient()
    token = get_token(client, reporter.email, "StrongPass123!")
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    response = client.post(
        "/api/reports/",
        {"content": content.id, "reason": "Inappropriate"},
        format="json",
    )
    assert response.status_code == 201

    report = Report.objects.get(content=content)
    assert report.status == ReportStatus.PENDING

    admin_client = APIClient()
    admin_token = get_token(admin_client, admin.email, "StrongPass123!")
    admin_client.credentials(HTTP_AUTHORIZATION=f"Bearer {admin_token}")

    resolve_response = admin_client.post(
        f"/api/admin/reports/{report.id}/resolve/",
        {"pause_content": True, "suspend_creator": False},
        format="json",
    )
    assert resolve_response.status_code == 200
    report.refresh_from_db()
    assert report.status == ReportStatus.RESOLVED
