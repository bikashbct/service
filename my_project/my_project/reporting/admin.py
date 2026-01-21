from django.contrib import admin

from my_project.reporting.models import Report


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
	list_display = ("content", "reported_by", "status", "created_at")
	list_filter = ("status",)
	search_fields = ("content__title", "reported_by__email")

# Register your models here.
