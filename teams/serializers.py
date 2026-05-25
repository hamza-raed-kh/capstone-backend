from rest_framework import serializers
from events.models import Event
from events.serializers import EventSerializer
from accounts.serializers import NestedUserSerializer
from .models import Team, TeamParticipant, TeamInvitation


class TeamParticipantSerializer(serializers.ModelSerializer):
    user_detail = NestedUserSerializer(source="user", read_only=True)

    class Meta:
        model = TeamParticipant
        fields = ("id", "team", "user", "user_detail", "status", "leader")
        read_only_fields = ("id",)


class TeamSerializer(serializers.ModelSerializer):
    members_count = serializers.IntegerField(read_only=True)
    event_detail = EventSerializer(source="event", read_only=True)
    participants = TeamParticipantSerializer(many=True, read_only=True)

    class Meta:
        model = Team
        fields = (
            "id", "event", "event_detail", "name", "picture",
            "status", "ranking", "members_count", "participants"
        )
        read_only_fields = ("id",)



class TeamInvitationSerializer(serializers.ModelSerializer):
    user_detail = NestedUserSerializer(source="user", read_only=True)

    class Meta:
        model = TeamInvitation
        fields = ("id", "team", "user", "user_detail", "status", "created_at")
        read_only_fields = ("id", "created_at")
