from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework.viewsets import ReadOnlyModelViewSet

from my_project.contentapp.api.serializers import AgeGroupSerializer
from my_project.contentapp.api.serializers import CategorySerializer
from my_project.contentapp.api.serializers import ContentCreateSerializer
from my_project.contentapp.api.serializers import ContentSerializer
from my_project.contentapp.models import AgeGroup
from my_project.contentapp.models import Category
from my_project.contentapp.models import Content
from my_project.contentapp.services import approve_content
from my_project.contentapp.services import create_content
from my_project.contentapp.services import pause_content
from my_project.contentapp.services import reject_content
from my_project.users.permissions import IsActiveAccount
from my_project.users.permissions import IsAdmin
from my_project.users.permissions import IsCreator


@extend_schema(tags=["Admin"])
class CategoryViewSet(ModelViewSet):
    serializer_class = CategorySerializer
    queryset = Category.objects.all()
    permission_classes = [IsAdmin]


@extend_schema(tags=["Admin"])
class AgeGroupViewSet(ModelViewSet):
    serializer_class = AgeGroupSerializer
    queryset = AgeGroup.objects.all()
    permission_classes = [IsAdmin]


@extend_schema(tags=["Content"])
class ContentViewSet(ModelViewSet):
    permission_classes = [IsCreator, IsActiveAccount]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["status", "category", "age_group", "type"]

    def get_queryset(self):
        return Content.objects.filter(creator=self.request.user).order_by("-created_at")

    def get_serializer_class(self):
        if self.action in {"create", "update", "partial_update"}:
            return ContentCreateSerializer
        return ContentSerializer

    def perform_create(self, serializer):
        content = create_content(creator=self.request.user, **serializer.validated_data)
        serializer.instance = content


@extend_schema(tags=["Admin", "Content"])
class AdminContentReviewViewSet(ReadOnlyModelViewSet):
    serializer_class = ContentSerializer
    queryset = Content.objects.select_related("creator", "category", "age_group").all()
    permission_classes = [IsAdmin, IsActiveAccount]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["status", "category", "age_group", "type"]

    @action(detail=True, methods=["post"], permission_classes=[IsAdmin, IsActiveAccount])
    def approve(self, request, pk=None):
        content = self.get_object()
        approve_content(content, actor=request.user)
        return Response({"status": content.status})

    @action(detail=True, methods=["post"], permission_classes=[IsAdmin, IsActiveAccount])
    def reject(self, request, pk=None):
        content = self.get_object()
        reason = request.data.get("reason", "")
        reject_content(content, actor=request.user, reason=reason)
        return Response({"status": content.status})

    @action(detail=True, methods=["post"], permission_classes=[IsAdmin, IsActiveAccount])
    def pause(self, request, pk=None):
        content = self.get_object()
        reason = request.data.get("reason", "")
        pause_content(content, actor=request.user, reason=reason)
        return Response({"status": content.status})
