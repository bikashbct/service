from django.db import models
from django.utils import timezone

from my_project.users.models import User


class DevicePlatform(models.TextChoices):
	ANDROID = "android", "Android"
	IOS = "ios", "iOS"
	WEB = "web", "Web"
	OTHER = "other", "Other"


class DeviceToken(models.Model):
	user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="device_tokens")
	token = models.CharField(max_length=512, unique=True)
	platform = models.CharField(max_length=20, choices=DevicePlatform.choices)
	is_active = models.BooleanField(default=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ["-updated_at"]

	def __str__(self) -> str:
		return f"{self.user.email} ({self.platform})"


class Notification(models.Model):
	recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifications")
	title = models.CharField(max_length=255)
	body = models.TextField()
	event_type = models.CharField(max_length=100, blank=True)
	data = models.JSONField(default=dict, blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	read_at = models.DateTimeField(null=True, blank=True)

	class Meta:
		ordering = ["-created_at"]

	def mark_read(self) -> None:
		if not self.read_at:
			self.read_at = timezone.now()
			self.save(update_fields=["read_at"])

# Create your models here.
