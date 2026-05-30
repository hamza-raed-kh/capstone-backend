from django.db import models


class Team(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft"
        PENDING = "pending"
        ACCEPTED = "accepted"
        REJECTED = "rejected"

    event = models.ForeignKey(
        "events.Event", on_delete=models.CASCADE, related_name="teams"
    )
    name = models.CharField(max_length=200)
    picture = models.ImageField(upload_to="team_pictures/", blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    ranking = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("ranking",)

    @property
    def members_count(self):
        return self.participants.filter(status=TeamParticipant.Status.ACCEPTED).count()

    def __str__(self):
        return f"{self.name} ({self.event.title})"


class TeamParticipant(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending"
        ACCEPTED = "accepted"
        REJECTED = "rejected"

    team = models.ForeignKey(
        Team, on_delete=models.CASCADE, related_name="participants"
    )
    user = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="team_participations"
    )
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    leader = models.BooleanField(default=False)

    class Meta:
        unique_together = ("team", "user")
        constraints = [
            models.UniqueConstraint(
                fields=("team",),
                condition=models.Q(leader=True),
                name="unique_team_leader",
            )
        ]

    def __str__(self):
        return f"{self.user} in {self.team} ({self.status})"


class TeamInvitation(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending"
        ACCEPTED = "accepted"
        REJECTED = "rejected"

    team = models.ForeignKey(
        Team, on_delete=models.CASCADE, related_name="invitations"
    )
    user = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="team_invitations"
    )
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("team", "user")

    def __str__(self):
        return f"{self.user} invited to {self.team.name} ({self.status})"
