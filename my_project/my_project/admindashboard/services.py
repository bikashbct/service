from __future__ import annotations

import shutil
from datetime import timedelta

from django.db import connection
from django.utils import timezone

from my_project.auditlog.models import ActivityLog
from my_project.contentapp.models import Content
from my_project.contentapp.models import ContentStatus
from my_project.users.constants import AccountStatus
from my_project.users.constants import UserRole
from my_project.users.models import User


def get_metrics() -> dict:
    total_users = User.objects.count()
    active_users = User.objects.filter(status=AccountStatus.ACTIVE, is_active=True).count()
    total_creators = User.objects.filter(role=UserRole.CREATOR).count()
    pending_creators = User.objects.filter(role=UserRole.CREATOR, status=AccountStatus.PENDING).count()
    total_content = Content.objects.count()

    now = timezone.now()
    last_week_start = now - timedelta(days=7)
    prev_week_start = now - timedelta(days=14)

    last_week_count = User.objects.filter(date_joined__gte=last_week_start).count()
    prev_week_count = User.objects.filter(
        date_joined__gte=prev_week_start,
        date_joined__lt=last_week_start,
    ).count()
    if prev_week_count == 0:
        growth = 100.0 if last_week_count > 0 else 0.0
    else:
        growth = ((last_week_count - prev_week_count) / prev_week_count) * 100.0

    return {
        "total_users": total_users,
        "active_users": active_users,
        "total_creators": total_creators,
        "pending_creator_approvals": pending_creators,
        "total_content": total_content,
        "growth_vs_last_week_percent": round(growth, 2),
    }


def get_system_health(base_dir) -> dict:
    db_ok = True
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:  # noqa: BLE001
        db_ok = False

    usage = shutil.disk_usage(str(base_dir))
    storage = {
        "total_bytes": usage.total,
        "used_bytes": usage.used,
        "free_bytes": usage.free,
    }

    auth_status = {
        "active_users": User.objects.filter(status=AccountStatus.ACTIVE).count(),
        "pending_users": User.objects.filter(status=AccountStatus.PENDING).count(),
        "suspended_users": User.objects.filter(status=AccountStatus.SUSPENDED).count(),
    }

    content_delivery = {
        "approved_content": Content.objects.filter(status=ContentStatus.APPROVED).count(),
        "pending_content": Content.objects.filter(status=ContentStatus.PENDING).count(),
    }

    return {
        "database": {"ok": db_ok},
        "storage": storage,
        "authentication": auth_status,
        "content_delivery": content_delivery,
    }


def get_recent_activity(limit: int = 10) -> list[dict]:
    logs = ActivityLog.objects.select_related("actor").all()[:limit]
    return [
        {
            "action": log.action,
            "actor": log.actor.email if log.actor else None,
            "target_type": log.target_type,
            "target_id": log.target_id,
            "created_at": log.created_at,
        }
        for log in logs
    ]
