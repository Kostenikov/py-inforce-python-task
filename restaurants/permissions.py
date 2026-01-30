from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsStaffOrAuthenticatedReadOnly(BasePermission):
    """ReadOnly permission if user is not marked as staff"""
    def has_permission(self, request, view):
        return (
            request.method in SAFE_METHODS and request.user.is_authenticated
        ) or request.user.is_staff
