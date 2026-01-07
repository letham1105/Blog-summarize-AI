from rest_framework import serializers
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import CustomUser, Profile

User = get_user_model()

# =====================================================
# 1️⃣ USER SERIALIZER (REGISTER / ADMIN)
# =====================================================

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(min_length=8, write_only=True)

    class Meta:
        model = CustomUser
        fields = (
            "id",
            "username",
            "email",
            "password",
            "is_staff",
            "is_superuser",
        )
        read_only_fields = ("is_staff", "is_superuser")

    def create(self, validated_data):
        user = CustomUser(
            username=validated_data["username"],
            email=validated_data.get("email"),
        )
        user.set_password(validated_data["password"])
        user.save()
        return user


# =====================================================
# 2️⃣ JWT LOGIN SERIALIZER
# =====================================================

class MyTokenObtainPairSerializer(TokenObtainPairSerializer):

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["username"] = user.username
        token["email"] = user.email
        token["is_staff"] = user.is_staff
        token["is_superuser"] = user.is_superuser
        return token


# =====================================================
# 3️⃣ PROFILE SERIALIZER (PROFILE PAGE)
# =====================================================

class ProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    full_name = serializers.CharField(source="user.get_full_name", read_only=True)
    profile_pic_url = serializers.SerializerMethodField()

    # THÊM 3 DÒNG NÀY
    followers_count = serializers.SerializerMethodField()
    following_count = serializers.SerializerMethodField()
    is_following = serializers.SerializerMethodField()

    class Meta:
        model = Profile
        fields = [
            "id", "username", "email", "full_name", "bio", "date_of_birth",
            "profile_pic", "profile_pic_url", "website_url", "facebook_url",
            "twitter_url", "instagram_url", "github_url", "linkedin_url",
            "followers_count", "following_count", "is_following",  # ← THÊM VÀO ĐÂY
        ]

    # THÊM 3 HÀM NÀY
    def get_followers_count(self, obj):
        return obj.user.followers.count()

    def get_following_count(self, obj):
        return obj.user.following.count()

    def get_is_following(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return request.user.following.filter(id=obj.user.id).exists()
        return False

    def get_profile_pic_url(self, obj):
        if obj.profile_pic:
            request = self.context.get("request")
            if request:
                return request.build_absolute_uri(obj.profile_pic.url)
            return obj.profile_pic.url
        return None


# =====================================================
# 4️⃣ USER PUBLIC SERIALIZER (FOLLOW / FOLLOWING)
# =====================================================

class UserPublicSerializer(serializers.ModelSerializer):
    followers_count = serializers.SerializerMethodField()
    following_count = serializers.SerializerMethodField()
    is_following = serializers.SerializerMethodField()

    class Meta:
        model = CustomUser
        fields = (
            "id",
            "username",
            "followers_count",
            "following_count",
            "is_following",
        )

    def get_followers_count(self, obj):
        return obj.followers.count()

    def get_following_count(self, obj):
        return obj.following.count()

    def get_is_following(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return False
        return obj.followers.filter(id=request.user.id).exists()
