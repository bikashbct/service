from django.contrib import admin

from my_project.contentapp.models import AgeGroup
from my_project.contentapp.models import Category
from my_project.contentapp.models import Content


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
	list_display = ("name", "created_at")
	search_fields = ("name",)


@admin.register(AgeGroup)
class AgeGroupAdmin(admin.ModelAdmin):
	list_display = ("name", "min_age", "max_age", "created_at")
	search_fields = ("name",)


@admin.register(Content)
class ContentAdmin(admin.ModelAdmin):
	list_display = ("title", "type", "status", "creator", "created_at", "approved_at")
	list_filter = ("status", "type", "category", "age_group")
	search_fields = ("title", "creator__email")

# Register your models here.
