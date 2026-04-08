from rest_framework.permissions import BasePermission


class IsLandlord(BasePermission):
    """
    Grants access only to users with an associated Landlord profile.
    Prevents regular users from accessing landlord-scoped endpoints.
    """
    message = "You must be a registered landlord to access this resource."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and hasattr(request.user, 'landlord_profile')
        )
