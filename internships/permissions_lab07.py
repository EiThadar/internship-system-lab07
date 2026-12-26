from rest_framework.permissions import SAFE_METHODS, BasePermission

class IsStudentOrReadOnly(BasePermission):
    message = "Only students can modify their own internship requests."

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        if request.method in SAFE_METHODS:
            return True

        return request.user.groups.filter(name="Student").exists()

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True

        return obj.student.user_id == request.user.pk