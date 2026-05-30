from rest_framework import serializers
from accounts.serializers import NestedUserSerializer
from .models import (
    EventType, Event, EventTopic,
    EventEditRequest, EventInvitation, FAQQuestion,
)


class EventTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = EventType
        fields = ("id", "name", "slug")
        read_only_fields = ("id",)


class EventSerializer(serializers.ModelSerializer):
    team_event_ranking = serializers.IntegerField(read_only=True)

    class Meta:
        model = Event
        fields = (
            "id", "organizer", "title", "event_type", "status",
            "visibility", "reward", "capacity", "team_size_min",
            "team_size_max", "location", "description", "banner",
            "start_date", "end_date", "topics", "created_at", "updated_at",
            "team_event_ranking",
        )
        read_only_fields = ("id", "organizer", "created_at", "updated_at")


class EventTopicSerializer(serializers.ModelSerializer):
    class Meta:
        model = EventTopic
        fields = ("id", "event", "topic")
        read_only_fields = ("id",)


class EventEditRequestSerializer(serializers.ModelSerializer):
    event_detail = EventSerializer(source="event", read_only=True)

    class Meta:
        model = EventEditRequest
        fields = (
            "id", "event", "event_detail", "requested_by", "admin_comment",
            "request_status", "description", "reward", "capacity",
            "team_size_min", "team_size_max", "banner", "start_date",
            "end_date", "location", "created_at",
        )
        read_only_fields = ("id", "requested_by", "created_at")


class EventInvitationSerializer(serializers.ModelSerializer):
    user_detail = NestedUserSerializer(source="user", read_only=True)

    class Meta:
        model = EventInvitation
        fields = ("id", "event", "user", "user_detail", "status", "created_at")
        read_only_fields = ("id", "created_at")


class FAQQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQQuestion
        fields = ("id", "event", "question_text", "answer_text", "position")
        read_only_fields = ("id",)
