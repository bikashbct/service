from django.contrib import admin

from my_project.auditlog.models import ActivityLog


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
	list_display = ("action", "actor", "target_type", "target_id", "created_at")
	list_filter = ("action", "target_type")
	search_fields = ("actor__email", "target_id")
	readonly_fields = ("actor", "action", "target_type", "target_id", "metadata", "created_at")

# Register your models here.
