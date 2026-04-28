from rest_framework.permissions import BasePermission


class IsAnalystOrAdmin(BasePermission):
    """
    Allows access to users in the Analyst or Admin group.
    Blocks everone else.
    """
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        # Superusers always pass
        if request.user.is_superuser:
            return True
        return request.user.groups.filter(
            name__in=['Analyst', 'Admin']
        ).exists()
        

class IsAdminGroup(BasePermission):
    """
    Allows access only to users in the Admin group.
    Used for destructive or privileged operations like launching scans.
    """
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.is_superuser:
            return True
        return request.user.groups.filter(name='Admin').exists()
