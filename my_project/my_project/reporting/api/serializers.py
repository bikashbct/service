from rest_framework import serializers

from my_project.reporting.models import Report


class ReportSerializer(serializers.ModelSerializer[Report]):
    content_title = serializers.CharField(source="content.title", read_only=True)
    reporter_email = serializers.CharField(source="reported_by.email", read_only=True)

    class Meta:
        model = Report
        fields = [
            "id",
            "content",
            "content_title",
            "reason",
            "reported_by",
            "reporter_email",
            "status",
            "created_at",
            "resolved_at",
        ]
        read_only_fields = ["id", "reported_by", "status", "created_at", "resolved_at"]
