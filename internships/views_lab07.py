from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from rest_framework import status, viewsets
from rest_framework.authentication import BasicAuthentication, SessionAuthentication
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response

from .permissions_lab07 import IsStudentOrReadOnly
from .models import InternshipRequest, StudentProfile
from .serializers_lab07 import (
    InternshipRequestSerializer,
    StudentProfileSerializer,
)

class StudentProfileViewSet(viewsets.ModelViewSet):
    authentication_classes = [BasicAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = StudentProfileSerializer

    def get_queryset(self):
        profiles = StudentProfile.objects.select_related("user")
        if self.request.user.is_staff:
            return profiles
        return profiles.filter(user=self.request.user)

    def perform_create(self, serializer):
        if StudentProfile.objects.filter(user=self.request.user).exists():
            raise ValidationError("You already have a student profile.")

        serializer.save(user=self.request.user)

class InternshipRequestViewSet(viewsets.ModelViewSet):
    authentication_classes = [BasicAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated, IsStudentOrReadOnly]
    serializer_class = InternshipRequestSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ["status"]
    search_fields = ["company_name"]

    def get_queryset(self):
        requests = InternshipRequest.objects.select_related("student__user")
        if self.request.user.is_staff:
            return requests
        return requests.filter(student__user=self.request.user)

    def check_student(self, student):
        user = self.request.user
        if not user.is_staff and student.user_id != user.pk:
            raise PermissionDenied("Use your own student profile.")

    def perform_create(self, serializer):
        student = serializer.validated_data.get("student")
        if student is not None:
            self.check_student(student)

        serializer.save()

    def perform_update(self, serializer):
        student = serializer.validated_data.get(
            "student", serializer.instance.student
        )
        self.check_student(student)
        serializer.save()

    @action(
        detail=True,
        methods=["post"],
        url_path="approve",
        permission_classes=[IsAdminUser],
    )
    def approve_request(self, request, pk=None):
        return self.set_request_status("APPROVED", "Internship request approved.")

    @action(
        detail=True,
        methods=["post"],
        url_path="reject",
        permission_classes=[IsAdminUser],
    )
    def reject_request(self, request, pk=None):
        return self.set_request_status("REJECTED", "Internship request rejected.")

    def set_request_status(self, new_status, message):
        internship_request = self.get_object()
        internship_request.status = new_status
        internship_request.save(update_fields=["status"])

        return Response(
            {
                "message": message,
                "data": self.get_serializer(internship_request).data,
            },
            status=status.HTTP_200_OK,
        )