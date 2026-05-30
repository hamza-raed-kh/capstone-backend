from rest_framework import viewsets, permissions
from rest_framework.exceptions import PermissionDenied
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.auth import get_user_model
from accounts.permissions import IsEventOrganizer
from notifications.models import Notification, NotificationRecipient
from teams.models import Team, TeamParticipant
from .models import Channel, Message
from .serializers import ChannelSerializer, MessageSerializer

User = get_user_model()


class ChannelViewSet(viewsets.ModelViewSet):
    queryset = Channel.objects.all()
    serializer_class = ChannelSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["event", "type"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsEventOrganizer()]

    def perform_create(self, serializer):
        event = serializer.validated_data["event"]
        if event.organizer != self.request.user and not self.request.user.is_staff:
            raise PermissionDenied("Only the event organizer can create channels.")
        serializer.save()


class MessageViewSet(viewsets.ModelViewSet):
    queryset = Message.objects.all()
    serializer_class = MessageSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["channel"]

    def get_permissions(self):
        if self.action in ("update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated()]
        if self.action == "create":
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        message = serializer.save(user=self.request.user)
        if message.channel.type == Channel.Type.ANNOUNCEMENT:
            event = message.channel.event
            participants = (
                user
                for user in User.objects.filter(
                    team_participations__team__event=event,
                    team_participations__team__status=Team.Status.ACCEPTED,
                    team_participations__status=TeamParticipant.Status.ACCEPTED,
                ).distinct()
                if user != self.request.user
            )
            notification = Notification.objects.create(
                type=Notification.Type.MESSAGE,
                actor=self.request.user,
                content=f"New announcement in {message.channel.name}: {message.content[:200]}",
                link=f"/community/{event.id}/{message.channel.id}",
                event=event,
            )
            NotificationRecipient.objects.bulk_create(
                [NotificationRecipient(notification=notification, recipient=user) for user in participants]
            )

    def perform_update(self, serializer):
        msg = self.get_object()
        if msg.user != self.request.user:
            raise PermissionDenied("You can only edit your own messages.")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.user != self.request.user:
            raise PermissionDenied("You can only delete your own messages.")
        instance.delete()
