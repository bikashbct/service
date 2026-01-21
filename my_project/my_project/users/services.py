from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from django.db import transaction
from django.utils import timezone

from my_project.auditlog.services import record_activity
from my_project.notificationcenter.services import notify_users
from my_project.users.constants import AccountStatus
from my_project.users.constants import UserRole
from my_project.users.models import User


@dataclass(frozen=True)
class ApprovalResult:
    user: User
    status: str


def _notify_admins_new_creator(user: User) -> None:
    admins = User.objects.filter(role=UserRole.ADMIN, status=AccountStatus.ACTIVE)
    notify_users(
        recipients=admins,
        title="New creator signup",
        body=f"{user.email} requested creator access.",
        data={"event": "creator_signup", "user_id": user.id},
    )


def _notify_superadmin_new_admin(user: User) -> None:
    superadmins = User.objects.filter(role=UserRole.SUPERADMIN, status=AccountStatus.ACTIVE)
    notify_users(
        recipients=superadmins,
        title="New admin signup",
        body=f"{user.email} requested admin access.",
        data={"event": "admin_signup", "user_id": user.id},
    )


@transaction.atomic
def create_user_with_role(email: str, password: str, role: str, name: str | None = None) -> User:
    user = User.objects.create_user(
        email=email,
        password=password,
        role=role,
        name=name or "",
    )
    if role == UserRole.CREATOR:
        _notify_admins_new_creator(user)
    if role == UserRole.ADMIN:
        _notify_superadmin_new_admin(user)
    record_activity(
        actor=None,
        action=f"signup_{role}",
        target=user,
        metadata={"email": user.email},
    )
    return user


@transaction.atomic
def approve_user(user: User, approver: User) -> ApprovalResult:
    user.status = AccountStatus.ACTIVE
    user.is_active = True
    user.approved_by = approver
    user.approved_at = timezone.now()
    user.status_changed_at = timezone.now()
    user.save(update_fields=[
        "status",
        "is_active",
        "approved_by",
        "approved_at",
        "status_changed_at",
    ])
    notify_users(
        recipients=[user],
        title="Account approved",
        body="Your account has been approved.",
        data={"event": "account_approved", "user_id": user.id},
    )
    record_activity(
        actor=approver,
        action="approve_user",
        target=user,
        metadata={"role": user.role},
    )
    return ApprovalResult(user=user, status="approved")


@transaction.atomic
def suspend_user(user: User, actor: User, reason: str | None = None) -> ApprovalResult:
    user.status = AccountStatus.SUSPENDED
    user.is_active = False
    user.status_changed_at = timezone.now()
    user.save(update_fields=["status", "is_active", "status_changed_at"])
    notify_users(
        recipients=[user],
        title="Account suspended",
        body=reason or "Your account has been suspended.",
        data={"event": "account_suspended", "user_id": user.id},
    )
    record_activity(
        actor=actor,
        action="suspend_user",
        target=user,
        metadata={"reason": reason or ""},
    )
    return ApprovalResult(user=user, status="suspended")


@transaction.atomic
def activate_user(user: User, actor: User) -> ApprovalResult:
    user.status = AccountStatus.ACTIVE
    user.is_active = True
    user.status_changed_at = timezone.now()
    user.save(update_fields=["status", "is_active", "status_changed_at"])
    notify_users(
        recipients=[user],
        title="Account activated",
        body="Your account is now active.",
        data={"event": "account_activated", "user_id": user.id},
    )
    record_activity(
        actor=actor,
        action="activate_user",
        target=user,
    )
    return ApprovalResult(user=user, status="activated")


def list_admins() -> Iterable[User]:
    return User.objects.filter(role__in=[UserRole.ADMIN, UserRole.SUPERADMIN])
