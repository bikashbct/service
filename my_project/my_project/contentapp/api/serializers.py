from rest_framework import serializers

from my_project.contentapp.models import AgeGroup
from my_project.contentapp.models import Category
from my_project.contentapp.models import Content


class CategorySerializer(serializers.ModelSerializer[Category]):
    class Meta:
        model = Category
        fields = ["id", "name", "description", "created_at"]
        read_only_fields = ["id", "created_at"]


class AgeGroupSerializer(serializers.ModelSerializer[AgeGroup]):
    class Meta:
        model = AgeGroup
        fields = ["id", "name", "min_age", "max_age", "created_at"]
        read_only_fields = ["id", "created_at"]


class ContentSerializer(serializers.ModelSerializer[Content]):
    category_name = serializers.CharField(source="category.name", read_only=True)
    age_group_name = serializers.CharField(source="age_group.name", read_only=True)
    creator_email = serializers.CharField(source="creator.email", read_only=True)

    class Meta:
        model = Content
        fields = [
            "id",
            "title",
            "type",
            "category",
            "category_name",
            "age_group",
            "age_group_name",
            "status",
            "creator",
            "creator_email",
            "created_at",
            "approved_at",
        ]
        read_only_fields = ["id", "status", "creator", "created_at", "approved_at"]


class ContentCreateSerializer(serializers.ModelSerializer[Content]):
    class Meta:
        model = Content
        fields = ["id", "title", "type", "category", "age_group", "status", "created_at", "approved_at"]
        read_only_fields = ["id", "status", "created_at", "approved_at"]
