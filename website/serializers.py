from rest_framework import serializers
from django.contrib.auth import get_user_model

from .models import Post, PostComment, PostCategory

User = get_user_model()


# 🔹 1️⃣ PHẢI ĐẶT Ở ĐÂY – TRƯỚC PostSerializer
class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username")


# 🔹 2️⃣ PostSerializer DÙNG AuthorSerializer
class PostSerializer(serializers.ModelSerializer):
    author = AuthorSerializer(read_only=True)

    category_name = serializers.CharField(
        source="category.title",
        read_only=True
    )

    summary_short = serializers.CharField(read_only=True, allow_null=True)
    summary_medium = serializers.CharField(read_only=True, allow_null=True)
    summary_detailed = serializers.CharField(read_only=True, allow_null=True)
    summary_generated_at = serializers.DateTimeField(read_only=True, allow_null=True)

    class Meta:
        model = Post
        fields = (
            "id",
            "title",
            "slug",
            "body",
            "snippet",
            "status",
            "likes",
            "published",
            "created",
            "updated",
            "author",
            "category",
            "category_name",
            "summary_short",
            "summary_medium",
            "summary_detailed",
            "summary_generated_at",
        )

        read_only_fields = (
            "slug",
            "published",
            "created",
            "updated",
            "author",
            "summary_short",
            "summary_medium",
            "summary_detailed",
            "summary_generated_at",
        )


class PostCommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = PostComment
        fields = ("id", "name", "email", "body", "created", "updated")


class PostCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = PostCategory
        fields = ("id", "title", "created", "updated")
