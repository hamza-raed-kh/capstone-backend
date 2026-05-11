from rest_framework import serializers
from .models import Notification, NotificationRecipient


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ("id", "type", "actor", "content", "link", "event", "created_at")
        read_only_fields = ("id", "created_at")


class NotificationRecipientSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationRecipient
        fields = ("id", "notification", "recipient", "is_read", "read_at")
        read_only_fields = ("id", "read_at")
