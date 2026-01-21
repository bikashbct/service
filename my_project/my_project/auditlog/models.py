from django.db import models

from my_project.users.models import User


class ActivityLog(models.Model):
	actor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
	action = models.CharField(max_length=200)
	target_type = models.CharField(max_length=200)
	target_id = models.CharField(max_length=64)
	metadata = models.JSONField(default=dict, blank=True)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ["-created_at"]

	def save(self, *args, **kwargs):
		if self.pk:
			raise ValueError("Activity logs are immutable.")
		return super().save(*args, **kwargs)

# Create your models here.
