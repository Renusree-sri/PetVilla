
from rest_framework.permissions import BasePermission


class IsSeller(BasePermission):
    message = 'Only sellers can access this feature.'

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and hasattr(request.user, 'profile')
            and request.user.profile.user_type == 'seller'
        )
