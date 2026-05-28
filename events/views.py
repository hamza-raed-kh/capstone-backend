from rest_framework import viewsets, status, permissions, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import OuterRef, Subquery
from accounts.permissions import IsEventOrganizer, IsStaffOrReadOnly
from .models import (
    EventType, Event, EventTopic,
    EventEditRequest, EventInvitation, FAQQuestion,
)
from .serializers import (
    EventTypeSerializer, EventSerializer, EventTopicSerializer,
    EventEditRequestSerializer, EventInvitationSerializer,
    FAQQuestionSerializer,
)
from .filters import EventFilter
from chat.models import Channel
from teams.models import Team


class EventTypeViewSet(viewsets.ModelViewSet):
    queryset = EventType.objects.all()
    serializer_class = EventTypeSerializer
    permission_classes = (IsStaffOrReadOnly,)


class EventViewSet(viewsets.ModelViewSet):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_class = EventFilter
    search_fields = ["title", "description"]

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
            defaults = {"visibility": Channel.Visibility.PUBLIC}
            Channel.objects.get_or_create(
                event=instance, name="announcements", type=Channel.Type.ANNOUNCEMENT,
                defaults={**defaults, "visibility": Channel.Visibility.PUBLIC},
            )
            Channel.objects.get_or_create(
                event=instance, name="general", type=Channel.Type.NORMAL,
                defaults=defaults,
            )


class EventTopicViewSet(viewsets.ModelViewSet):
    queryset = EventTopic.objects.all()
    serializer_class = EventTopicSerializer
    permission_classes = (IsStaffOrReadOnly,)


class EventEditRequestViewSet(viewsets.ModelViewSet):
    queryset = EventEditRequest.objects.all()
    serializer_class = EventEditRequestSerializer

    def get_permissions(self):
        if self.action in ("approve", "reject"):
            return [permissions.IsAdminUser()]
        if self.action in ("update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated()]
        if self.action == "create":
            return [permissions.IsAuthenticated()]
        if self.action in ("list", "retrieve"):
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(requested_by=self.request.user)

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        req = self.get_object()
        if req.request_status != EventEditRequest.RequestStatus.PENDING:
            return Response(
                {"detail": f"Request already {req.request_status}"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        event = req.event
        if req.title:
            event.title = req.title
        if req.description:
            event.description = req.description
        if req.start_date:
            event.start_date = req.start_date
        if req.end_date:
            event.end_date = req.end_date
        if req.location:
            event.location = req.location
        if req.event_type_id:
            event.event_type = req.event_type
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

    def get_permissions(self):
        if self.action in ("accept", "decline"):
            return [permissions.IsAuthenticated()]
        if self.action in ("create",):
            return [permissions.IsAuthenticated()]
        if self.action in ("update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated()]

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

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsEventOrganizer()]
