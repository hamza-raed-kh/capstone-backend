from rest_framework import serializers
from events.models import Event
from events.serializers import EventSerializer
from .models import Team, TeamParticipant


class TeamSerializer(serializers.ModelSerializer):
    members_count = serializers.IntegerField(read_only=True)
    event_detail = EventSerializer(source="event", read_only=True)

    class Meta:
        model = Team
        fields = (
            "id", "event", "event_detail", "name", "picture",
            "status", "ranking", "members_count",
        )
        read_only_fields = ("id",)


class TeamParticipantSerializer(serializers.ModelSerializer):
    class Meta:
        model = TeamParticipant
        fields = ("id", "team", "user", "status", "leader")
        read_only_fields = ("id",)
