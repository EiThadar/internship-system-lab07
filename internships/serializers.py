from django.contrib.auth import get_user_model
from rest_framework import serializers

from accounts.models import InternshipRequest


class StudentSummarySerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()

    class Meta:
        model = get_user_model()
        fields = ["username", "email", "role"]

    def get_role(self, user):
        if user.is_superuser:
            return "Admin"

        group = user.groups.order_by("name").first()
        return group.name if group else "No role assigned"


class InternshipRequestSerializer(serializers.ModelSerializer):
    student = StudentSummarySerializer(read_only=True)
    start_date = serializers.DateField(required=True)
    end_date = serializers.DateField(required=True)

    class Meta:
        model = InternshipRequest
        fields = [
            "id",
            "student",
            "company_name",
            "position",
            "start_date",
            "end_date",
            "status",
            "created_at",
        ]
        read_only_fields = ["id", "student", "status", "created_at"]

    def validate(self, attrs):
        start_date = attrs.get(
            "start_date", getattr(self.instance, "start_date", None)
        )
        end_date = attrs.get(
            "end_date", getattr(self.instance, "end_date", None)
        )

        if (start_date is None) != (end_date is None):
            raise serializers.ValidationError(
                "Provide both a start date and an end date."
            )

        if start_date is not None and end_date is not None:
            if start_date >= end_date:
                raise serializers.ValidationError({
                    "end_date": "End date must be later than start date."
                })

        return attrs