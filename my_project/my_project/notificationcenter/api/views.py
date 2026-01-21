from rest_framework.decorators import action
from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework.viewsets import ReadOnlyModelViewSet

from my_project.notificationcenter.api.serializers import DeviceTokenSerializer
from my_project.notificationcenter.api.serializers import NotificationSerializer
from my_project.notificationcenter.models import DeviceToken
from my_project.notificationcenter.models import Notification
from my_project.users.permissions import IsActiveAccount


@extend_schema(tags=["Auth"])
class DeviceTokenViewSet(ModelViewSet):
    serializer_class = DeviceTokenSerializer
    permission_classes = [IsActiveAccount]

    def get_queryset(self):
        return DeviceToken.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


@extend_schema(tags=["Auth"])
class NotificationViewSet(ReadOnlyModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [IsActiveAccount]

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)

    @action(detail=True, methods=["post"], permission_classes=[IsActiveAccount])
    def mark_read(self, request, pk=None):
        notification = self.get_object()
        notification.mark_read()
        return Response({"status": "read"})
