from rest_framework.permissions import BasePermission

class IsSuperuser(BasePermission):
    """Only the single configured Django superuser can use the application API."""
    message = 'Only the administrator account can access this resource.'
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_superuser)
