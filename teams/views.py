from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from accounts.permissions import IsTeamLeaderOrReadOnly
from chat.models import Channel
from .models import Team, TeamParticipant
from .serializers import TeamSerializer, TeamParticipantSerializer


class TeamViewSet(viewsets.ModelViewSet):
    queryset = Team.objects.all()
    serializer_class = TeamSerializer

    def get_queryset(self):
        qs = Team.objects.all()
        user_id = self.request.query_params.get("user")
        if user_id:
            qs = qs.filter(participants__user_id=user_id, participants__status=TeamParticipant.Status.ACCEPTED)
        return qs.distinct()

    def get_permissions(self):
        if self.action in ("update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated(), IsTeamLeaderOrReadOnly()]
        if self.action in ("approve", "reject", "create"):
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

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        team = self.get_object()
        if team.event.organizer != request.user and not request.user.is_staff:
            raise PermissionDenied("Only the event organizer can approve teams.")
        if team.status != Team.Status.PENDING:
            return Response(
                {"detail": f"Team already {team.status}"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        team.status = Team.Status.ACCEPTED
        team.save()
        Channel.objects.get_or_create(
            event=team.event, team=team, name="support",
            defaults={
                "type": Channel.Type.NORMAL,
                "visibility": Channel.Visibility.PRIVATE,
                "access": Channel.Access.ANY_AUTH,
            },
        )
        Channel.objects.get_or_create(
            event=team.event, team=team, name="discussion",
            defaults={
                "type": Channel.Type.NORMAL,
                "visibility": Channel.Visibility.PRIVATE,
                "access": Channel.Access.ANY_AUTH,
            },
        )
        return Response(TeamSerializer(team).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        team = self.get_object()
        if team.event.organizer != request.user and not request.user.is_staff:
            raise PermissionDenied("Only the event organizer can reject teams.")
        if team.status != Team.Status.PENDING:
            return Response(
                {"detail": f"Team already {team.status}"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        team.status = Team.Status.REJECTED
        team.save()
        return Response(TeamSerializer(team).data)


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
