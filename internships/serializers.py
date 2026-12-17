from rest_framework import serializers

from accounts.models import InternshipRequest


class InternshipRequestSerializer(serializers.ModelSerializer):
    student_username = serializers.ReadOnlyField(source="student.username")
    start_date = serializers.DateField(required=True)
    end_date = serializers.DateField(required=True)

    class Meta:
        model = InternshipRequest
        fields = [
            "id",
            "student",
            "student_username",
            "company_name",
            "position",
            "start_date",
            "end_date",
            "status",
            "created_at",
        ]
        read_only_fields = ["id", "student", "status", "created_at"]