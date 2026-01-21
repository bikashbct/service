from django.contrib import admin

from my_project.notificationcenter.models import DeviceToken
from my_project.notificationcenter.models import Notification


@admin.register(DeviceToken)
class DeviceTokenAdmin(admin.ModelAdmin):
	list_display = ("user", "platform", "is_active", "updated_at")
	search_fields = ("user__email", "token")
	list_filter = ("platform", "is_active")


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
	list_display = ("recipient", "title", "event_type", "created_at", "read_at")
	search_fields = ("recipient__email", "title")
	list_filter = ("event_type",)

# Register your models here.
