from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import OpenApiExample
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.generics import CreateAPIView
from rest_framework.mixins import ListModelMixin
from rest_framework.mixins import RetrieveModelMixin
from rest_framework.mixins import UpdateModelMixin
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from my_project.users.constants import UserRole
from my_project.users.models import User
from my_project.users.permissions import IsActiveAccount
from my_project.users.permissions import IsAdmin
from my_project.users.permissions import IsSuperAdmin
from my_project.users.services import activate_user
from my_project.users.services import approve_user
from my_project.users.services import create_user_with_role
from my_project.users.services import suspend_user

from .serializers import AdminUserSerializer
from .serializers import SignupSerializer
from .serializers import StatusActionSerializer
from .serializers import UserMeSerializer
from .serializers import UserSerializer


@extend_schema(tags=["Auth"])
class UserViewSet(RetrieveModelMixin, ListModelMixin, UpdateModelMixin, GenericViewSet):
    serializer_class = UserSerializer
    queryset = User.objects.all()
    lookup_field = "pk"
    permission_classes = [IsActiveAccount]

    def get_queryset(self, *args, **kwargs):
        assert isinstance(self.request.user.id, int)
        return self.queryset.filter(id=self.request.user.id)

    @action(detail=False)
    def me(self, request):
        serializer = UserMeSerializer(request.user, context={"request": request})
        return Response(status=status.HTTP_200_OK, data=serializer.data)


@extend_schema(
    tags=["Auth"],
    examples=[
        OpenApiExample(
            "Creator signup",
            value={"email": "creator@example.com", "password": "StrongPass123!", "name": "Creator"},
            request_only=True,
        ),
        OpenApiExample(
            "Signup response",
            value={"email": "creator@example.com", "name": "Creator"},
            response_only=True,
        ),
    ],
)
class CreatorSignupView(CreateAPIView):
    serializer_class = SignupSerializer
    permission_classes = [AllowAny]

    def perform_create(self, serializer):
        create_user_with_role(
            email=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
            role=UserRole.CREATOR,
            name=serializer.validated_data.get("name"),
        )


@extend_schema(
    tags=["Auth"],
    examples=[
        OpenApiExample(
            "Admin signup",
            value={"email": "admin@example.com", "password": "StrongPass123!", "name": "Admin"},
            request_only=True,
        ),
        OpenApiExample(
            "Signup response",
            value={"email": "admin@example.com", "name": "Admin"},
            response_only=True,
        ),
    ],
)
class AdminSignupView(CreateAPIView):
    serializer_class = SignupSerializer
    permission_classes = [AllowAny]

    def perform_create(self, serializer):
        create_user_with_role(
            email=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
            role=UserRole.ADMIN,
            name=serializer.validated_data.get("name"),
        )


@extend_schema(tags=["Admin"])
class AdminUserViewSet(ListModelMixin, RetrieveModelMixin, UpdateModelMixin, GenericViewSet):
    serializer_class = AdminUserSerializer
    queryset = User.objects.all().order_by("-date_joined")
    permission_classes = [IsAdmin, IsActiveAccount]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["role", "status"]
    lookup_field = "pk"

    @action(detail=True, methods=["post"], permission_classes=[IsAdmin, IsActiveAccount])
    def approve(self, request, pk=None):
        user = self.get_object()
        result = approve_user(user=user, approver=request.user)
        return Response({"status": result.status})

    @action(detail=True, methods=["post"], permission_classes=[IsAdmin, IsActiveAccount])
    def suspend(self, request, pk=None):
        serializer = StatusActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = self.get_object()
        result = suspend_user(user=user, actor=request.user, reason=serializer.validated_data.get("reason"))
        return Response({"status": result.status})

    @action(detail=True, methods=["post"], permission_classes=[IsSuperAdmin, IsActiveAccount])
    def activate(self, request, pk=None):
        user = self.get_object()
        result = activate_user(user=user, actor=request.user)
        return Response({"status": result.status})
