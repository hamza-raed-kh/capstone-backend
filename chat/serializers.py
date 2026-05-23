from rest_framework import serializers
from .models import Channel, Message


class ChannelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Channel
        fields = ("id", "event", "team", "name", "visibility", "type", "access")
        read_only_fields = ("id",)


class MessageSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Message
        fields = ("id", "channel", "user", "content", "created_at")
        read_only_fields = ("id", "user", "created_at")
