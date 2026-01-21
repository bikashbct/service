from rest_framework import serializers

from my_project.notificationcenter.models import DeviceToken
from my_project.notificationcenter.models import Notification


class DeviceTokenSerializer(serializers.ModelSerializer[DeviceToken]):
    class Meta:
        model = DeviceToken
        fields = ["id", "token", "platform", "is_active", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]


class NotificationSerializer(serializers.ModelSerializer[Notification]):
    class Meta:
        model = Notification
        fields = ["id", "title", "body", "event_type", "data", "created_at", "read_at"]
        read_only_fields = fields
