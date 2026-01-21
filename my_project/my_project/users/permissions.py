from rest_framework.permissions import BasePermission

from my_project.users.constants import AccountStatus
from my_project.users.constants import UserRole


class IsActiveAccount(BasePermission):
    message = "Account is not active."

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and user.status == AccountStatus.ACTIVE
            and user.is_active
        )


class IsSuperAdmin(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.role == UserRole.SUPERADMIN)


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and user.role in {UserRole.ADMIN, UserRole.SUPERADMIN}
        )


class IsCreator(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.role == UserRole.CREATOR)
