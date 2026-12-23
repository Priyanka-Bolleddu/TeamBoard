from rest_framework.permissions import BasePermission

from .models import Company


class IsAdminUser(BasePermission):

    message = "Only TeamBoard administrators can access this endpoint."

    def has_permission(self, request, view):

        if not request.user.is_authenticated:
            return False

        company = getattr(request.user, 'company', None)

        if company is None:
            return False

        return company.role == Company.Role.ADMIN