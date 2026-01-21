from django.db import models

from my_project.contentapp.models import Content
from my_project.users.models import User


class ReportStatus(models.TextChoices):
	PENDING = "pending", "Pending"
	RESOLVED = "resolved", "Resolved"
	IGNORED = "ignored", "Ignored"


class Report(models.Model):
	content = models.ForeignKey(Content, on_delete=models.CASCADE, related_name="reports")
	reason = models.TextField()
	reported_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reports")
	status = models.CharField(max_length=20, choices=ReportStatus.choices, default=ReportStatus.PENDING)
	created_at = models.DateTimeField(auto_now_add=True)
	resolved_at = models.DateTimeField(null=True, blank=True)

	class Meta:
		ordering = ["-created_at"]

	def __str__(self) -> str:
		return f"Report {self.id} - {self.content_id}"

# Create your models here.
