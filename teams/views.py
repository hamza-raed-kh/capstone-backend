from rest_framework import viewsets, permissions
from rest_framework.exceptions import PermissionDenied
from accounts.permissions import IsTeamLeaderOrReadOnly
from .models import Team, TeamParticipant
from .serializers import TeamSerializer, TeamParticipantSerializer


class TeamViewSet(viewsets.ModelViewSet):
    queryset = Team.objects.all()
    serializer_class = TeamSerializer

    def get_permissions(self):
        if self.action in ("update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated(), IsTeamLeaderOrReadOnly()]
        if self.action == "create":
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        team = serializer.save()
        TeamParticipant.objects.create(
            team=team,
            user=self.request.user,
            status=TeamParticipant.Status.ACCEPTED,
            leader=True,
        )


class TeamParticipantViewSet(viewsets.ModelViewSet):
    queryset = TeamParticipant.objects.all()
    serializer_class = TeamParticipantSerializer

    def get_permissions(self):
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        team = serializer.validated_data["team"]
        user = serializer.validated_data.get("user", self.request.user)
        if not TeamParticipant.objects.filter(
            team=team, user=self.request.user, leader=True,
            status=TeamParticipant.Status.ACCEPTED,
        ).exists() and self.request.user != user:
            raise PermissionDenied("Only the team leader can add members.")
        serializer.save()

    def perform_update(self, serializer):
        participant = self.get_object()
        team = participant.team
        if not TeamParticipant.objects.filter(
            team=team, user=self.request.user, leader=True,
            status=TeamParticipant.Status.ACCEPTED,
        ).exists() and participant.user != self.request.user:
            raise PermissionDenied("Only the team leader or the participant can edit this.")
        serializer.save()

    def perform_destroy(self, instance):
        team = instance.team
        if not TeamParticipant.objects.filter(
            team=team, user=self.request.user, leader=True,
            status=TeamParticipant.Status.ACCEPTED,
        ).exists() and instance.user != self.request.user:
            raise PermissionDenied("Only the team leader or the participant can remove this.")
        instance.delete()
