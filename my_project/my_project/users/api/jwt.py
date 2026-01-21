from rest_framework import serializers
from drf_spectacular.utils import OpenApiExample
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView

from my_project.users.constants import AccountStatus
from my_project.users.models import User


class ActiveUserTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        email = attrs.get("email")
        password = attrs.get("password")
        user = User.objects.filter(email__iexact=email).first()
        if not user or not user.check_password(password):
            raise serializers.ValidationError("No active account found with the given credentials.")
        if user.status != AccountStatus.ACTIVE or not user.is_active:
            raise serializers.ValidationError("Account is not active.")

        refresh = self.get_token(user)
        data = {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
            "user": {
                "id": user.id,
                "email": user.email,
                "role": user.role,
                "status": user.status,
                "name": user.name,
            },
        }
        return data


@extend_schema(
    tags=["Auth"],
    examples=[
        OpenApiExample(
            "Token request",
            value={"email": "user@example.com", "password": "StrongPass123!"},
            request_only=True,
        ),
        OpenApiExample(
            "Token response",
            value={"access": "<jwt>", "refresh": "<jwt>", "user": {"id": 1}},
            response_only=True,
        ),
    ],
)
class ActiveUserTokenObtainPairView(TokenObtainPairView):
    serializer_class = ActiveUserTokenObtainPairSerializer
