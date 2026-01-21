from rest_framework import serializers

from my_project.users.constants import AccountStatus
from my_project.users.constants import UserRole
from my_project.users.models import User


class UserSerializer(serializers.ModelSerializer[User]):
    class Meta:
        model = User
        fields = ["id", "name", "email", "role", "status", "date_joined", "url"]
        read_only_fields = ["id", "email", "role", "status", "date_joined", "url"]

        extra_kwargs = {
            "url": {"view_name": "api:user-detail", "lookup_field": "pk"},
        }


class UserMeSerializer(serializers.ModelSerializer[User]):
    class Meta:
        model = User
        fields = ["name", "url"]
        extra_kwargs = {
            "url": {"view_name": "api:user-detail", "lookup_field": "pk"},
        }


class AdminUserSerializer(serializers.ModelSerializer[User]):
    class Meta:
        model = User
        fields = [
            "id",
            "name",
            "email",
            "role",
            "status",
            "date_joined",
            "is_active",
        ]
        read_only_fields = ["id", "email", "date_joined"]


class SignupSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    name = serializers.CharField(required=False, allow_blank=True)

    def validate(self, attrs):
        if User.objects.filter(email=attrs["email"]).exists():
            raise serializers.ValidationError({"email": "Email is already registered."})
        return attrs


class StatusActionSerializer(serializers.Serializer):
    reason = serializers.CharField(required=False, allow_blank=True)


class RoleStatusFilterSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=UserRole.choices, required=False)
    status = serializers.ChoiceField(choices=AccountStatus.choices, required=False)
