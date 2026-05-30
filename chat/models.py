from django.db import models


class Channel(models.Model):
    class Visibility(models.TextChoices):
        PUBLIC = "public"
        PRIVATE = "private"

    class Type(models.TextChoices):
        ANNOUNCEMENT = "announcement"
        NORMAL = "normal"

    class Access(models.TextChoices):
        ANY_AUTH = "any_auth"
        PARTICIPANTS = "participants"

    event = models.ForeignKey(
        "events.Event", on_delete=models.CASCADE, related_name="channels"
    )
    team = models.ForeignKey(
        "teams.Team", on_delete=models.CASCADE, null=True, blank=True,
        related_name="channels",
    )
    name = models.CharField(max_length=200)
    visibility = models.CharField(
        max_length=10, choices=Visibility.choices, default=Visibility.PRIVATE
    )
    type = models.CharField(max_length=20, choices=Type.choices, default=Type.NORMAL)
    access = models.CharField(
        max_length=20, choices=Access.choices, default=Access.ANY_AUTH
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("team", "name"),
                condition=models.Q(team__isnull=False),
                name="unique_team_channel",
            )
        ]
        ordering = ("name",)

    def __str__(self):
        return f"{self.name} ({self.event.title})"


class Message(models.Model):
    channel = models.ForeignKey(
        Channel, on_delete=models.CASCADE, related_name="messages"
    )
    user = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="messages"
    )
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("created_at",)

    def __str__(self):
        return f"{self.user} in {self.channel}"
