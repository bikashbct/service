from django.db import transaction

from my_project.auditlog.services import record_activity
from my_project.contentapp.models import Content
from my_project.notificationcenter.services import notify_users


@transaction.atomic
def create_content(*, creator, title, type, category, age_group) -> Content:
    content = Content.objects.create(
        creator=creator,
        title=title,
        type=type,
        category=category,
        age_group=age_group,
    )
    record_activity(actor=creator, action="create_content", target=content)
    return content


@transaction.atomic
def approve_content(content: Content, actor) -> Content:
    content.approve()
    content.save(update_fields=["status", "approved_at"])
    notify_users(
        recipients=[content.creator],
        title="Content approved",
        body=f"Your content '{content.title}' was approved.",
        data={"event": "content_approved", "content_id": content.id},
    )
    record_activity(actor=actor, action="approve_content", target=content)
    return content


@transaction.atomic
def reject_content(content: Content, actor, reason: str = "") -> Content:
    content.reject()
    content.save(update_fields=["status", "approved_at"])
    notify_users(
        recipients=[content.creator],
        title="Content rejected",
        body=reason or f"Your content '{content.title}' was rejected.",
        data={"event": "content_rejected", "content_id": content.id},
    )
    record_activity(actor=actor, action="reject_content", target=content, metadata={"reason": reason})
    return content


@transaction.atomic
def pause_content(content: Content, actor, reason: str = "") -> Content:
    content.pause()
    content.save(update_fields=["status"])
    notify_users(
        recipients=[content.creator],
        title="Content paused",
        body=reason or f"Your content '{content.title}' was paused.",
        data={"event": "content_paused", "content_id": content.id},
    )
    record_activity(actor=actor, action="pause_content", target=content, metadata={"reason": reason})
    return content

