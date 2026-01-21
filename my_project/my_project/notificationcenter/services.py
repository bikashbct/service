from __future__ import annotations

import json
import logging
from typing import Iterable

import firebase_admin
from firebase_admin import credentials
from firebase_admin import messaging
from django.conf import settings

from my_project.notificationcenter.models import DeviceToken
from my_project.notificationcenter.models import Notification
from my_project.users.models import User

logger = logging.getLogger(__name__)


def _get_firebase_app():
    if not settings.FIREBASE_ENABLED:
        return None
    if firebase_admin._apps:
        return firebase_admin.get_app()

    cred = None
    if settings.FIREBASE_CREDENTIALS_JSON:
        cred = credentials.Certificate(json.loads(settings.FIREBASE_CREDENTIALS_JSON))
    elif settings.FIREBASE_CREDENTIALS_PATH:
        cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)

    if not cred:
        logger.warning("Firebase enabled but no credentials provided.")
        return None

    return firebase_admin.initialize_app(cred)


def notify_users(
    *,
    recipients: Iterable[User],
    title: str,
    body: str,
    data: dict | None = None,
    event_type: str | None = None,
) -> None:
    data = data or {}
    recipients = list(recipients)
    notifications = [
        Notification(
            recipient=user,
            title=title,
            body=body,
            data=data,
            event_type=event_type or data.get("event", ""),
        )
        for user in recipients
    ]
    Notification.objects.bulk_create(notifications)

    app = _get_firebase_app()
    if not app:
        return

    tokens = list(
        DeviceToken.objects.filter(user__in=recipients, is_active=True)
        .values_list("token", flat=True)
    )
    if not tokens:
        return

    message = messaging.MulticastMessage(
        tokens=tokens,
        notification=messaging.Notification(title=title, body=body),
        data={str(k): str(v) for k, v in data.items()},
    )
    try:
        messaging.send_multicast(message, app=app)
    except Exception:  # noqa: BLE001
        logger.exception("Failed to send FCM notifications")
