from django.db import models
from django.utils import timezone

from my_project.users.models import User


class Category(models.Model):
	name = models.CharField(max_length=120, unique=True)
	description = models.TextField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ["name"]

	def __str__(self) -> str:
		return self.name


class AgeGroup(models.Model):
	name = models.CharField(max_length=50, unique=True)
	min_age = models.PositiveIntegerField()
	max_age = models.PositiveIntegerField()
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ["min_age"]

	def __str__(self) -> str:
		return self.name


class ContentType(models.TextChoices):
	VIDEO = "video", "Video"
	STORY = "story", "Story"
	GAME = "game", "Game"
	AUDIO = "audio", "Audio"
	OTHER = "other", "Other"


class ContentStatus(models.TextChoices):
	PENDING = "pending", "Pending"
	APPROVED = "approved", "Approved"
	REJECTED = "rejected", "Rejected"
	PAUSED = "paused", "Paused"


class Content(models.Model):
	title = models.CharField(max_length=255)
	type = models.CharField(max_length=20, choices=ContentType.choices)
	category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="contents")
	age_group = models.ForeignKey(AgeGroup, on_delete=models.PROTECT, related_name="contents")
	status = models.CharField(
		max_length=20,
		choices=ContentStatus.choices,
		default=ContentStatus.PENDING,
	)
	creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name="contents")
	created_at = models.DateTimeField(auto_now_add=True)
	approved_at = models.DateTimeField(null=True, blank=True)

	class Meta:
		ordering = ["-created_at"]
		indexes = [
			models.Index(fields=["status"]),
			models.Index(fields=["creator", "status"]),
		]

	def approve(self) -> None:
		self.status = ContentStatus.APPROVED
		self.approved_at = timezone.now()

	def reject(self) -> None:
		self.status = ContentStatus.REJECTED
		self.approved_at = None

	def pause(self) -> None:
		self.status = ContentStatus.PAUSED

# Create your models here.
