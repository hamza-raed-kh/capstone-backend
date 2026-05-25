from django.db import models


class Notification(models.Model):
    class Type(models.TextChoices):
        FOLLOW = "follow"
        BLOCK = "block"
        EVENT_INVITE = "event_invite"
        TEAM_INVITE = "team_invite"
        TEAM_STATUS = "team_status"
        EVENT_UPDATE = "event_update"
        SUBMISSION = "submission"
        MESSAGE = "message"
        SYSTEM = "system"

    type = models.CharField(max_length=20, choices=Type.choices)
    actor = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="acted_notifications"
    )
    content = models.TextField()
    link = models.URLField(blank=True, null=True)
    event = models.ForeignKey(
        "events.Event", on_delete=models.CASCADE, null=True, blank=True,
        related_name="notifications",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self):
        return f"[{self.type}] {self.actor}: {self.content[:50]}"


class NotificationRecipient(models.Model):
    notification = models.ForeignKey(
        Notification, on_delete=models.CASCADE, related_name="recipients"
    )
    recipient = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="notifications"
    )
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ("notification", "recipient")

    def __str__(self):
        return f"{self.recipient} → {self.notification}"
