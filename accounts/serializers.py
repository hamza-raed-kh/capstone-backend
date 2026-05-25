from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import User, UserBlock, UserFollower, UserInterest
from topics.serializers import TopicSerializer


class AdminTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        if not self.user.is_staff:
            raise serializers.ValidationError(
                "Only staff users can access the admin panel."
            )
        return data


class UserSerializer(serializers.ModelSerializer):
    profile_picture = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "first_name",
            "last_name",
            "date_of_birth",
            "bio",
            "gender",
            "profile_picture",
            "theme",
            "created_at",
            "is_active",
            "is_staff",
        )
        read_only_fields = ("id", "email", "created_at", "is_active", "is_staff")

    def get_profile_picture(self, obj):
        if obj.profile_picture:
            request = self.context.get("request")
            if request:
                url = obj.profile_picture.url
                if not url.startswith("/"):
                    url = "/" + url
                return request.build_absolute_uri(url)
            return obj.profile_picture.url
        return ""


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = (
            "email",
            "password",
            "first_name",
            "last_name",
            "date_of_birth",
            "gender",
        )

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserInterestSerializer(serializers.ModelSerializer):
    topic = TopicSerializer(read_only=True)

    class Meta:
        model = UserInterest
        fields = ("id", "topic")
        read_only_fields = ("id",)


class NestedUserSerializer(serializers.ModelSerializer):
    profile_picture = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name", "profile_picture")

    def get_profile_picture(self, obj):
        if obj.profile_picture:
            request = self.context.get("request")
            if request:
                url = obj.profile_picture.url
                if not url.startswith("/"):
                    url = "/" + url
                return request.build_absolute_uri(url)
            return obj.profile_picture.url
        return ""


class UserBlockSerializer(serializers.ModelSerializer):
    blocker_detail = NestedUserSerializer(source="blocker", read_only=True)
    blocked_detail = NestedUserSerializer(source="blocked", read_only=True)

    class Meta:
        model = UserBlock
        fields = ("id", "blocker", "blocker_detail", "blocked", "blocked_detail", "created_at")
        read_only_fields = ("id", "blocker", "created_at")


class UserFollowerSerializer(serializers.ModelSerializer):
    follower_detail = NestedUserSerializer(source="follower", read_only=True)
    followed_detail = NestedUserSerializer(source="followed", read_only=True)

    class Meta:
        model = UserFollower
        fields = (
            "id",
            "followed",
            "followed_detail",
            "follower",
            "follower_detail",
            "created_at",
        )
        read_only_fields = ("id", "created_at")


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField()
    new_password = serializers.CharField(min_length=8)
    confirm_new_password = serializers.CharField()

    def validate_current_password(self, value):
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect.")
        return value

    def validate(self, data):
        if data["new_password"] != data["confirm_new_password"]:
            raise serializers.ValidationError({"confirm_new_password": "Passwords do not match."})
        return data
