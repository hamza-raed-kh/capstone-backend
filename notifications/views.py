from rest_framework import viewsets, permissions
from accounts.permissions import IsStaffOrReadOnly
from .models import Notification, NotificationRecipient
from .serializers import NotificationSerializer, NotificationRecipientSerializer


class NotificationViewSet(viewsets.ModelViewSet):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer

    def get_queryset(self):
        if self.action in ("list", "retrieve"):
            return Notification.objects.filter(
                recipients__recipient=self.request.user,
            ).distinct()
        return Notification.objects.all()

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [permissions.IsAdminUser()]


class NotificationRecipientViewSet(viewsets.ModelViewSet):
    queryset = NotificationRecipient.objects.all()
    serializer_class = NotificationRecipientSerializer

    def get_queryset(self):
        if self.action in ("list", "retrieve"):
            return NotificationRecipient.objects.filter(recipient=self.request.user)
        return NotificationRecipient.objects.all()

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [permissions.IsAdminUser()]
