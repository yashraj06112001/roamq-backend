from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView

from apps.users.models import CustomUser


# =============================================================================
# Base helper
# =============================================================================

def _get_role(request: Request) -> str:
    """
    Safely extract the role from the authenticated user.
    Returns an empty string if the user is anonymous or has no role attribute,
    ensuring all permission checks fail gracefully for unauthenticated requests.
    """
    user = getattr(request, "user", None)
    if user is None or not user.is_authenticated:
        return ""
    return getattr(user, "role", "")


# =============================================================================
# Concrete permission classes
# (import and use these in permission_classes on each view)
# =============================================================================

class IsSuperAdmin(BasePermission):
    """
    Grants access ONLY to users with role='superadmin'.

    Use for:
        - Changing any user's role
        - Creating admin-level accounts
        - Deleting other admin/superadmin accounts
        - Any destructive or system-wide operation
    """
    message = "Only superadmins are authorised to perform this action."

    def has_permission(self, request: Request, view: APIView) -> bool:
        return _get_role(request) == CustomUser.ROLE_SUPERADMIN


class IsAdminOrSuperAdmin(BasePermission):
    """
    Grants access to users with role='admin' OR role='superadmin'.
    SuperAdmin inherits all Admin privileges (additive hierarchy).

    Use for:
        - Listing all users
        - Reading/editing packages, bookings, guests
        - Adding credits to any user
    """
    message = "Only admins or superadmins are authorised to perform this action."

    def has_permission(self, request: Request, view: APIView) -> bool:
        # is_admin property on CustomUser returns True for both admin & superadmin
        user = getattr(request, "user", None)
        if user is None or not user.is_authenticated:
            return False
        return user.is_admin   # defined as a property on CustomUser


class IsOwnerOrAdminOrSuperAdmin(BasePermission):
    """
    Grants access when the authenticated user is:
        a) The resource owner  (request.user.id == view's user_id kwarg), OR
        b) An admin or superadmin

    Use for:
        - GET/PATCH on a user's own profile  (users can only edit themselves)
        - Admins can read/edit any profile
    """
    message = "You can only access your own profile unless you are an admin."

    def has_permission(self, request: Request, view: APIView) -> bool:
        user = getattr(request, "user", None)
        if user is None or not user.is_authenticated:
            return False
        # Admins/superadmins always pass
        if user.is_admin:
            return True
        # Regular users pass only if the target user_id matches their own id
        target_user_id = view.kwargs.get("user_id")
        if target_user_id is not None:
            return user.id == int(target_user_id)
        return False


class IsAuthenticatedUser(BasePermission):
    """
    Grants access to any authenticated user regardless of role.
    Equivalent to DRF's built-in IsAuthenticated but named explicitly
    so the codebase is self-documenting.

    Use for:
        - Endpoints every logged-in user should reach
          (e.g., /api/auth/me/, /api/auth/logout/)
    """
    message = "Authentication credentials were not provided or are invalid."

    def has_permission(self, request: Request, view: APIView) -> bool:
        user = getattr(request, "user", None)
        return user is not None and user.is_authenticated
