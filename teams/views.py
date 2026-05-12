from rest_framework import viewsets, permissions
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
        if self.action == "create":
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]
