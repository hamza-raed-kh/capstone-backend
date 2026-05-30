from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from django.contrib.auth import get_user_model
from accounts.permissions import IsTeamLeaderOrReadOnly
from chat.models import Channel
from notifications.models import Notification, NotificationRecipient
from .models import Team, TeamParticipant, TeamInvitation
from .serializers import TeamSerializer, TeamParticipantSerializer, TeamInvitationSerializer

User = get_user_model()


class TeamViewSet(viewsets.ModelViewSet):
    queryset = Team.objects.all()
    serializer_class = TeamSerializer

    def get_queryset(self):
        qs = Team.objects.all()
        user_id = self.request.query_params.get("user")
        if user_id:
            qs = qs.filter(participants__user_id=user_id, participants__status=TeamParticipant.Status.ACCEPTED)
        user_any_status = self.request.query_params.get("user_any_status")
        if user_any_status:
            qs = qs.filter(participants__user_id=user_any_status)
        event_id = self.request.query_params.get("event")
        if event_id:
            qs = qs.filter(event_id=event_id)
        return qs.distinct()

    def get_permissions(self):
        if self.action in ("update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated(), IsTeamLeaderOrReadOnly()]
        if self.action in ("approve", "reject", "create", "submit", "invite"):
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
        notif = Notification.objects.create(
            type=Notification.Type.TEAM_STATUS,
            actor=request.user,
            content=f"Your team \"{team.name}\" has been approved!",
            link=f"/competition/{team.event.id}",
            event=team.event,
        )
        for participant in team.participants.filter(status=TeamParticipant.Status.ACCEPTED):
            NotificationRecipient.objects.create(
                notification=notif,
                recipient=participant.user,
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
        leader = team.participants.filter(leader=True, status=TeamParticipant.Status.ACCEPTED).first()
        if leader:
            notif = Notification.objects.create(
                type=Notification.Type.TEAM_STATUS,
                actor=request.user,
                content=f"Your team \"{team.name}\" has been rejected.",
                link=f"/competition/{team.event.id}",
                event=team.event,
            )
            NotificationRecipient.objects.create(
                notification=notif,
                recipient=leader.user,
            )
        return Response(TeamSerializer(team).data)

    @action(detail=True, methods=["post"])
    def withdraw(self, request, pk=None):
        team = self.get_object()
        if not team.participants.filter(user=request.user, leader=True, status=TeamParticipant.Status.ACCEPTED).exists():
            raise PermissionDenied("Only the team leader can withdraw.")
        if team.status not in (Team.Status.PENDING, Team.Status.ACCEPTED):
            return Response(
                {"detail": f"Team already {team.status}."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        team.status = Team.Status.DRAFT
        team.save()
        if team.channels.exists():
            team.channels.all().delete()
        return Response(TeamSerializer(team).data)

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        team = self.get_object()
        if not team.participants.filter(user=request.user, leader=True, status=TeamParticipant.Status.ACCEPTED).exists():
            raise PermissionDenied("Only the team leader can submit.")
        if team.status not in (Team.Status.DRAFT, Team.Status.REJECTED):
            return Response(
                {"detail": f"Team already {team.status}"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        pending_invites = team.invitations.filter(status=TeamInvitation.Status.PENDING)
        if pending_invites.exists():
            return Response(
                {"detail": "Cannot submit while members are pending.", "pending_members": [i.user.email for i in pending_invites]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        team.status = Team.Status.PENDING
        team.save()
        return Response(TeamSerializer(team).data)

    @action(detail=True, methods=["get"])
    def application_preview(self, request, pk=None):
        team = self.get_object()
        if team.event.organizer != request.user and not request.user.is_staff:
            raise PermissionDenied("Only the event organizer can view applications.")
            
        from submissions.models import TextAnswer, NumericAnswer, ChoiceAnswer
        text_answers = TextAnswer.objects.filter(team=team).select_related("question")
        num_answers = NumericAnswer.objects.filter(team=team).select_related("question")
        choice_answers = ChoiceAnswer.objects.filter(team=team).select_related("choice__question")
        
        results = []
        for a in text_answers:
            results.append({"question": a.question.content, "answer": a.answer_text})
        for a in num_answers:
            results.append({"question": a.question.content, "answer": str(a.answer_num)})
        for a in choice_answers:
            results.append({"question": a.choice.question.content, "answer": a.choice.content})
            
        return Response(results)

    @action(detail=True, methods=["post"])
    def invite(self, request, pk=None):
        team = self.get_object()
        if not team.participants.filter(user=request.user, leader=True, status=TeamParticipant.Status.ACCEPTED).exists():
            raise PermissionDenied("Only the team leader can invite members.")
        if team.status != Team.Status.DRAFT:
            return Response(
                {"detail": "Can only invite while the application is a draft."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        email = request.data.get("email")
        if not email:
            return Response({"detail": "Email is required."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            invited_user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"detail": "No user found with that email."}, status=status.HTTP_404_NOT_FOUND)
        if invited_user == request.user:
            return Response({"detail": "You cannot invite yourself."}, status=status.HTTP_400_BAD_REQUEST)
        if team.invitations.filter(user=invited_user).exclude(status=TeamInvitation.Status.REJECTED).exists():
            return Response({"detail": "User has already been invited to this team."}, status=status.HTTP_400_BAD_REQUEST)
        if TeamParticipant.objects.filter(team=team, user=invited_user).exists():
            return Response({"detail": "User is already a member of this team."}, status=status.HTTP_400_BAD_REQUEST)
        current_count = team.participants.filter(status=TeamParticipant.Status.ACCEPTED).count()
        pending_invites = team.invitations.filter(status=TeamInvitation.Status.PENDING).count()
        max_size = team.event.team_size_max or 1
        if current_count + pending_invites >= max_size:
            return Response(
                {"detail": f"Team is at full capacity ({max_size})."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        invitation = TeamInvitation.objects.create(
            team=team,
            user=invited_user,
            status=TeamInvitation.Status.PENDING,
        )
        notification = Notification.objects.create(
            type=Notification.Type.TEAM_INVITE,
            actor=request.user,
            content=f"You've been invited to join \"{team.name}\"",
            link=f"/competition/{team.event.id}?invite={invitation.id}",
            event=team.event,
        )
        NotificationRecipient.objects.create(
            notification=notification,
            recipient=invited_user,
        )
        serializer = TeamInvitationSerializer(invitation)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class TeamParticipantViewSet(viewsets.ModelViewSet):
    queryset = TeamParticipant.objects.all()
    serializer_class = TeamParticipantSerializer

    def get_queryset(self):
        qs = TeamParticipant.objects.all()
        team_id = self.request.query_params.get("team")
        if team_id:
            qs = qs.filter(team_id=team_id)
        user_id = self.request.query_params.get("user")
        if user_id:
            qs = qs.filter(user_id=user_id)
        return qs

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
        is_organizer = team.event.organizer == self.request.user or self.request.user.is_staff
        is_leader = TeamParticipant.objects.filter(
            team=team, user=self.request.user, leader=True,
            status=TeamParticipant.Status.ACCEPTED,
        ).exists()
        if not is_leader and participant.user != self.request.user and not is_organizer:
            raise PermissionDenied("Only the team leader, the participant, or the organizer can edit this.")
        serializer.save()

    def perform_destroy(self, instance):
        team = instance.team
        if not TeamParticipant.objects.filter(
            team=team, user=self.request.user, leader=True,
            status=TeamParticipant.Status.ACCEPTED,
        ).exists() and instance.user != self.request.user:
            raise PermissionDenied("Only the team leader or the participant can remove this.")
        if instance.user == self.request.user and not instance.leader and team.status == Team.Status.ACCEPTED:
            raise PermissionDenied("Cannot leave an accepted team.")
        instance.delete()


class TeamInvitationViewSet(viewsets.ModelViewSet):
    queryset = TeamInvitation.objects.all()
    serializer_class = TeamInvitationSerializer

    def get_queryset(self):
        qs = TeamInvitation.objects.all()
        team_id = self.request.query_params.get("team")
        if team_id:
            qs = qs.filter(team_id=team_id)
        user_id = self.request.query_params.get("user")
        if user_id:
            qs = qs.filter(user_id=user_id)
        return qs

    def get_permissions(self):
        if self.action in ("destroy",):
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated()]

    def perform_destroy(self, instance):
        team = instance.team
        if not team.participants.filter(user=self.request.user, leader=True, status=TeamParticipant.Status.ACCEPTED).exists():
            raise PermissionDenied("Only the team leader can cancel invitations.")
        Notification.objects.filter(
            type=Notification.Type.TEAM_INVITE,
            link__contains=f"?invite={instance.id}",
        ).delete()
        instance.delete()

    @action(detail=True, methods=["post"])
    def accept(self, request, pk=None):
        invitation = self.get_object()
        if invitation.user != request.user:
            return Response(status=status.HTTP_403_FORBIDDEN)
        if invitation.status != TeamInvitation.Status.PENDING:
            return Response(
                {"detail": f"Invitation already {invitation.status}."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        TeamParticipant.objects.create(
            team=invitation.team,
            user=request.user,
            status=TeamParticipant.Status.ACCEPTED,
            leader=False,
        )
        invitation.status = TeamInvitation.Status.ACCEPTED
        invitation.save()
        leader = invitation.team.participants.filter(leader=True, status=TeamParticipant.Status.ACCEPTED).first()
        if leader and leader.user != request.user:
            notif = Notification.objects.create(
                type=Notification.Type.TEAM_INVITE,
                actor=request.user,
                content=f"{request.user.first_name} {request.user.last_name} accepted your invitation to \"{invitation.team.name}\"",
                link=f"/competition/{invitation.team.event.id}",
                event=invitation.team.event,
            )
            NotificationRecipient.objects.create(
                notification=notif,
                recipient=leader.user,
            )
        return Response(TeamInvitationSerializer(invitation).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        invitation = self.get_object()
        if invitation.user != request.user:
            return Response(status=status.HTTP_403_FORBIDDEN)
        if invitation.status != TeamInvitation.Status.PENDING:
            return Response(
                {"detail": f"Invitation already {invitation.status}."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        invitation.status = TeamInvitation.Status.REJECTED
        invitation.save()
        leader = invitation.team.participants.filter(leader=True, status=TeamParticipant.Status.ACCEPTED).first()
        if leader and leader.user != request.user:
            notif = Notification.objects.create(
                type=Notification.Type.TEAM_INVITE,
                actor=request.user,
                content=f"{request.user.first_name} {request.user.last_name} rejected your invitation to \"{invitation.team.name}\"",
                link=f"/competition/{invitation.team.event.id}",
                event=invitation.team.event,
            )
            NotificationRecipient.objects.create(
                notification=notif,
                recipient=leader.user,
            )
        return Response(TeamInvitationSerializer(invitation).data)
