from rest_framework import serializers
from .models import Team, TeamParticipant


class TeamSerializer(serializers.ModelSerializer):
    members_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Team
        fields = (
            "id", "event", "name", "picture",
            "status", "ranking", "members_count",
        )
        read_only_fields = ("id",)


class TeamParticipantSerializer(serializers.ModelSerializer):
    class Meta:
        model = TeamParticipant
        fields = ("id", "team", "user", "status", "leader")
        read_only_fields = ("id",)
