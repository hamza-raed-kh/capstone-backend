from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Channel, Message

User = get_user_model()


class UserBriefSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "first_name", "last_name")


class ChannelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Channel
        fields = ("id", "event", "team", "name", "visibility", "type", "access")
        read_only_fields = ("id",)


class MessageSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(read_only=True)
    user_first_name = serializers.CharField(
        source="user.first_name",
        read_only=True,
    )
    user_last_name = serializers.CharField(
        source="user.last_name",
        read_only=True,
    )
    user_profile_picture = serializers.ImageField(
        source="user.profile_picture",
        read_only=True,
    )

    class Meta:
        model = Message
        fields = ("id", "channel", "user", "user_first_name", "user_last_name", "user_profile_picture", "content", "created_at")
        read_only_fields = ("id", "user", "created_at")
