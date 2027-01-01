from rest_framework.permissions import SAFE_METHODS, BasePermission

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
    """Build a permission class for any combination of roles."""

    class _RolesRequired(HasRole):
        allowed_roles = roles

    return _RolesRequired


def read_all_write_roles(*roles):
    """Any active logged-in user can read. Only the given roles can write."""

    class _ReadAllWriteRoles(HasRole):
        allowed_roles = roles

        def has_permission(self, request, view):
            if request.method in SAFE_METHODS:
                user = request.user
                return bool(user and user.is_authenticated and user.is_active)
            return super().has_permission(request, view)

    return _ReadAllWriteRoles

def roles_by_action(read_roles, write_roles):
    """Different roles for reading (GET) and writing (POST/PATCH/...)."""

    class _RolesByAction(HasRole):
        def has_permission(self, request, view):
            user = request.user
            if not (user and user.is_authenticated and user.is_active):
                return False
            roles = read_roles if request.method in SAFE_METHODS else write_roles
            return user.role in roles

    return _RolesByAction