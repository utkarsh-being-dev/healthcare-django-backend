from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsCreatorOrReadOnly(BasePermission):
    """Anyone logged in can read, only the creator can change or delete."""

    message = "Only the user who created this record can modify it."

    def has_object_permission(self, request, view, obj):
        return request.method in SAFE_METHODS or obj.created_by == request.user
