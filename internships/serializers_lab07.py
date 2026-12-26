from decimal import Decimal

from django.db import transaction
from rest_framework import serializers

from .models import InternshipRequest, StudentProfile

class StudentProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="user.get_full_name", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = StudentProfile
        fields = ["id", "student_id", "full_name", "email", "gpa", "major"]

    def validate_gpa(self, value):
        if value < Decimal("2.00"):
            raise serializers.ValidationError(
                "GPA must be at least 2.00 to apply for an internship."
            )
        return value


class StudentProfileInputSerializer(StudentProfileSerializer):
    class Meta(StudentProfileSerializer.Meta):
        fields = ["student_id", "gpa", "major"]
        extra_kwargs = {"student_id": {"validators": []}}


class InternshipRequestSerializer(serializers.ModelSerializer):
    student_detail = StudentProfileSerializer(source="student", read_only=True)
    student_profile = StudentProfileInputSerializer(write_only=True, required=False)

    class Meta:
        model = InternshipRequest
        fields = [
            "id",
            "student",
            "student_detail",
            "student_profile",
            "company_name",
            "position",
            "start_date",
            "end_date",
            "status",
            "created_at",
        ]
        read_only_fields = ["id", "status", "created_at"]
        extra_kwargs = {"student": {"required": False}}

    def validate(self, attrs):
        start_date = attrs.get(
            "start_date", getattr(self.instance, "start_date", None)
        )
        end_date = attrs.get(
            "end_date", getattr(self.instance, "end_date", None)
        )

        if start_date is not None and end_date is not None:
            if end_date <= start_date:
                raise serializers.ValidationError({
                    "end_date": "End date must be strictly after the start date."
                })

        profile_data = attrs.get("student_profile")

        if profile_data is not None and "student" in attrs:
            raise serializers.ValidationError({
                "student_profile": "Send either student or student_profile."
            })

        if self.instance is None and profile_data is None and "student" not in attrs:
            raise serializers.ValidationError({
                "student": "Provide a student ID or a nested student_profile."
            })

        if profile_data is not None:
            if self.instance is None:
                user = self.context["request"].user
                if StudentProfile.objects.filter(user=user).exists():
                    raise serializers.ValidationError({
                        "student_profile": (
                            "You already have a profile. Use its ID to create "
                            "another request."
                        )
                    })

            student_id = profile_data.get("student_id")
            if student_id is not None:
                matches = StudentProfile.objects.filter(student_id=student_id)
                if self.instance is not None:
                    matches = matches.exclude(pk=self.instance.student_id)
                if matches.exists():
                    raise serializers.ValidationError({
                        "student_profile": {
                            "student_id": "This student ID is already in use."
                        }
                    })

        return attrs

    @transaction.atomic
    def create(self, validated_data):
        profile_data = validated_data.pop("student_profile", None)
        if profile_data is not None:
            validated_data["student"] = StudentProfile.objects.create(
                user=self.context["request"].user,
                **profile_data,
            )

        return super().create(validated_data)

    @transaction.atomic
    def update(self, instance, validated_data):
        profile_data = validated_data.pop("student_profile", None)
        if profile_data is not None:
            profile = instance.student
            for field, value in profile_data.items():
                setattr(profile, field, value)
            profile.save()

        return super().update(instance, validated_data)