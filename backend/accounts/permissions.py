from rest_framework.permissions import BasePermission

from .models import User


class HasRole(BasePermission):
    """Allow only active, logged-in users whose role is in allowed_roles."""

    allowed_roles = ()

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and user.is_active
            and user.role in self.allowed_roles
        )


class IsAdmin(HasRole):
    allowed_roles = (User.Role.ADMIN,)


class IsPharmacist(HasRole):
    allowed_roles = (User.Role.PHARMACIST,)


class IsCashier(HasRole):
    allowed_roles = (User.Role.CASHIER,)


class IsInventoryManager(HasRole):
    allowed_roles = (User.Role.INVENTORY_MANAGER,)


def roles_required(*roles):
    """Build a permission class for any combination of roles.

    Example: permission_classes = [roles_required(User.Role.ADMIN, User.Role.PHARMACIST)]
    """

    class _RolesRequired(HasRole):
        allowed_roles = roles

    return _RolesRequired