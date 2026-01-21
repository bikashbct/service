from __future__ import annotations

from typing import Any

from my_project.auditlog.models import ActivityLog


def record_activity(*, actor, action: str, target, metadata: dict | None = None) -> ActivityLog:
    target_type = "system"
    target_id = "0"
    if target is not None:
        target_type = target._meta.label_lower
        target_id = str(target.pk)
    return ActivityLog.objects.create(
        actor=actor,
        action=action,
        target_type=target_type,
        target_id=target_id,
        metadata=metadata or {},
    )
