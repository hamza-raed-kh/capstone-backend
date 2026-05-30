from rest_framework import viewsets, status, permissions, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import OuterRef, Subquery
from accounts.permissions import IsEventOrganizer, IsStaffOrReadOnly
from teams.models import TeamParticipant
from .models import (
    EventType, Event, EventTopic,
    EventEditRequest, EventInvitation, FAQQuestion,
)
from .serializers import (
    EventTypeSerializer, EventSerializer, EventTopicSerializer,
    EventEditRequestSerializer, EventInvitationSerializer,
    FAQQuestionSerializer,
)

from chat.models import Channel
from teams.models import Team
from .filters import EventFilter, EventEditRequestFilter


class EventTypeViewSet(viewsets.ModelViewSet):
    queryset = EventType.objects.all()
    serializer_class = EventTypeSerializer
    permission_classes = (IsStaffOrReadOnly,)


class EventViewSet(viewsets.ModelViewSet):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_class = EventFilter
    search_fields = ["title", "description", "reward", "location"]

    @action(detail=False, methods=["get"])
    def participated(self, request):
        user_id = request.query_params.get("user_id")
        user_id = user_id or request.user

        user_rankings = Team.objects.filter(
            event=OuterRef("pk"),
            participants__user_id=user_id,
            participants__status="accepted"
        ).order_by("-ranking").values("ranking")[:1]

        queryset = self.get_queryset().filter(
            teams__participants__user_id=user_id,
            teams__participants__status="accepted",
            teams__status="accepted",
            teams__ranking__gt=0,
            # status=Event.Status.CLOSED,
        ).annotate(
            team_event_ranking=Subquery(user_rankings)
        ).distinct()

        serializer = self.get_serializer(queryset, many=True)

        return Response(serializer.data)

    def get_permissions(self):
        if self.action in ("update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated(), IsEventOrganizer()]
        if self.action == "create":
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        serializer.save(organizer=self.request.user)

    def perform_update(self, serializer):
        event = self.get_object()
        was_pending = event.status == "pending"
        instance = serializer.save()
        if was_pending and instance.status == "open":
            Channel.objects.get_or_create(
                event=instance, name="announcements",
                defaults={
                    "type": Channel.Type.ANNOUNCEMENT,
                    "visibility": Channel.Visibility.PUBLIC,
                    "access": Channel.Access.ANY_AUTH,
                },
            )
            Channel.objects.get_or_create(
                event=instance, name="general",
                defaults={
                    "type": Channel.Type.NORMAL,
                    "visibility": Channel.Visibility.PUBLIC,
                    "access": Channel.Access.PARTICIPANTS,
                },
            )
            Channel.objects.get_or_create(
                event=instance, name="public",
                defaults={
                    "type": Channel.Type.NORMAL,
                    "visibility": Channel.Visibility.PUBLIC,
                    "access": Channel.Access.ANY_AUTH,
                },
            )

    @action(detail=True, methods=["post"])
    def invite(self, request, pk=None):
        event = self.get_object()
        if event.organizer != request.user and not request.user.is_staff:
            raise PermissionDenied("Only the event organizer can invite users.")
        
        email = request.data.get("email")
        username = request.data.get("username")
        from django.contrib.auth import get_user_model
        User = get_user_model()
        
        try:
            if email:
                invited_user = User.objects.get(email=email)
            elif username:
                invited_user = User.objects.get(username=username)
            else:
                return Response({"detail": "Username or email is required."}, status=status.HTTP_400_BAD_REQUEST)
        except User.DoesNotExist:
            return Response({"detail": "User not found."}, status=status.HTTP_404_NOT_FOUND)
            
        if invited_user == request.user:
            return Response({"detail": "You cannot invite yourself."}, status=status.HTTP_400_BAD_REQUEST)
            
        if event.invitations.filter(user=invited_user).exclude(status=EventInvitation.Status.REJECTED).exists():
            return Response({"detail": "User has already been invited."}, status=status.HTTP_400_BAD_REQUEST)
            
        invitation = EventInvitation.objects.create(
            event=event,
            user=invited_user,
            status=EventInvitation.Status.PENDING,
        )
        
        from notifications.models import Notification, NotificationRecipient
        notification = Notification.objects.create(
            type=Notification.Type.EVENT_INVITE,
            actor=request.user,
            content=f"You've been invited to participate in '{event.title}'",
            link=f"/competition/{event.id}",
            event=event,
        )
        NotificationRecipient.objects.create(
            notification=notification,
            recipient=invited_user,
        )
        
        return Response(EventInvitationSerializer(invitation).data, status=status.HTTP_201_CREATED)

class EventTopicViewSet(viewsets.ModelViewSet):
    queryset = EventTopic.objects.all()
    serializer_class = EventTopicSerializer
    permission_classes = (IsStaffOrReadOnly,)


class EventEditRequestViewSet(viewsets.ModelViewSet):
    queryset = EventEditRequest.objects.all()
    serializer_class = EventEditRequestSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_class = EventEditRequestFilter

    def get_permissions(self):
        if self.action in ("approve", "reject"):
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return EventEditRequest.objects.all()
        return EventEditRequest.objects.filter(requested_by=user)

    def perform_create(self, serializer):
        serializer.save(requested_by=self.request.user)

    def perform_update(self, serializer):
        req = self.get_object()
        if req.requested_by != self.request.user and not self.request.user.is_staff:
            raise PermissionDenied("You do not own this edit request.")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.requested_by != self.request.user and not self.request.user.is_staff:
            raise PermissionDenied("You do not own this edit request.")
        instance.delete()

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        req = self.get_object()
        if req.request_status != EventEditRequest.RequestStatus.PENDING:
            return Response(
                {"detail": f"Request already {req.request_status}"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        event = req.event
        if req.description:
            event.description = req.description
        if req.reward:
            event.reward = req.reward
        if req.capacity is not None:
            event.capacity = req.capacity
        if req.team_size_min is not None:
            event.team_size_min = req.team_size_min
        if req.team_size_max is not None:
            event.team_size_max = req.team_size_max
        if req.banner:
            event.banner = req.banner
        if req.start_date:
            event.start_date = req.start_date
        if req.end_date:
            event.end_date = req.end_date
        if req.location:
            event.location = req.location
        event.save()
        req.request_status = EventEditRequest.RequestStatus.APPROVED
        req.save()
        return Response(EventEditRequestSerializer(req).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        req = self.get_object()
        if req.request_status != EventEditRequest.RequestStatus.PENDING:
            return Response(
                {"detail": f"Request already {req.request_status}"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        req.request_status = EventEditRequest.RequestStatus.REJECTED
        req.save()
        return Response(EventEditRequestSerializer(req).data)


class EventInvitationViewSet(viewsets.ModelViewSet):
    queryset = EventInvitation.objects.all()
    serializer_class = EventInvitationSerializer

    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["event", "user", "status"]

    def get_queryset(self):
        user = self.request.user
        if self.action in ("list", "retrieve"):
            from django.db.models import Q
            return EventInvitation.objects.filter(Q(user=user) | Q(event__organizer=user))
        return EventInvitation.objects.all()

    def get_permissions(self):
        if self.action in ("accept", "decline"):
            return [permissions.IsAuthenticated()]
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        event = serializer.validated_data["event"]
        if event.organizer != self.request.user and not self.request.user.is_staff:
            raise PermissionDenied("Only the event organizer can send invitations.")
        invitation = serializer.save()
        
        from notifications.models import Notification, NotificationRecipient
        notification = Notification.objects.create(
            type=Notification.Type.EVENT_INVITE,
            actor=self.request.user,
            content=f"You have been invited to participate in '{event.title}'!",
            link=f"/competition/{event.id}",
            event=event,
        )
        NotificationRecipient.objects.create(
            notification=notification,
            recipient=invitation.user,
        )

    def perform_update(self, serializer):
        invitation = self.get_object()
        event = invitation.event
        if event.organizer != self.request.user and not self.request.user.is_staff:
            raise PermissionDenied("Only the event organizer can modify invitations.")
        serializer.save()

    def perform_destroy(self, instance):
        event = instance.event
        if event.organizer != self.request.user and not self.request.user.is_staff:
            raise PermissionDenied("Only the event organizer can remove invitations.")
        instance.delete()

    @action(detail=True, methods=["post"])
    def accept(self, request, pk=None):
        invitation = self.get_object()
        if invitation.user != request.user:
            return Response(status=status.HTTP_403_FORBIDDEN)
        if invitation.status != EventInvitation.Status.PENDING:
            return Response(
                {"detail": f"Invitation already {invitation.status}"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        invitation.status = EventInvitation.Status.ACCEPTED
        invitation.save()
        return Response(EventInvitationSerializer(invitation).data)

    @action(detail=True, methods=["post"])
    def decline(self, request, pk=None):
        invitation = self.get_object()
        if invitation.user != request.user:
            return Response(status=status.HTTP_403_FORBIDDEN)
        if invitation.status != EventInvitation.Status.PENDING:
            return Response(
                {"detail": f"Invitation already {invitation.status}"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        invitation.status = EventInvitation.Status.DECLINED
        invitation.save()
        return Response(EventInvitationSerializer(invitation).data)


class FAQQuestionViewSet(viewsets.ModelViewSet):
    queryset = FAQQuestion.objects.all()
    serializer_class = FAQQuestionSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["event"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsEventOrganizer()]

    def perform_create(self, serializer):
        event = serializer.validated_data["event"]
        if event.organizer != self.request.user and not self.request.user.is_staff:
            raise PermissionDenied("Only the event organizer can manage FAQs.")
        serializer.save()
