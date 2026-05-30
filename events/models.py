from django.db import models


class EventType(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)

    class Meta:
        ordering = ("name",)

    def __str__(self):
        return self.name


class Event(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft"
        OPEN = "open"
        CLOSED = "closed"
        PENDING = "pending"

    class Visibility(models.TextChoices):
        PUBLIC = "public"
        PRIVATE = "private"

    organizer = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="organized_events"
    )
    title = models.CharField(max_length=200)
    event_type = models.ForeignKey(
        EventType, on_delete=models.SET_NULL, null=True, related_name="events"
    )
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    visibility = models.CharField(max_length=10, choices=Visibility.choices, default=Visibility.PUBLIC)
    reward = models.CharField(max_length=200, blank=True)
    capacity = models.PositiveIntegerField(null=True, blank=True)
    team_size_min = models.PositiveIntegerField(default=1)
    team_size_max = models.PositiveIntegerField(default=1)
    location = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    banner = models.ImageField(upload_to="event_banners/", blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    topics = models.ManyToManyField(
        "topics.Topic", through="events.EventTopic", blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self):
        return self.title


class EventTopic(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    topic = models.ForeignKey("topics.Topic", on_delete=models.CASCADE)

    class Meta:
        unique_together = ("event", "topic")

    def __str__(self):
        return f"{self.event} → {self.topic}"


class EventEditRequest(models.Model):
    class RequestStatus(models.TextChoices):
        PENDING = "pending"
        APPROVED = "approved"
        REJECTED = "rejected"

    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name="edit_requests"
    )
    requested_by = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="edit_requests"
    )
    admin_comment = models.TextField(blank=True)
    request_status = models.CharField(
        max_length=10, choices=RequestStatus.choices, default=RequestStatus.PENDING
    )
    description = models.TextField(blank=True)
    reward = models.CharField(max_length=200, blank=True)
    capacity = models.PositiveIntegerField(null=True, blank=True)
    team_size_min = models.PositiveIntegerField(null=True, blank=True)
    team_size_max = models.PositiveIntegerField(null=True, blank=True)
    banner = models.ImageField(upload_to="edit_request_banners/", blank=True, null=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    location = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Edit request #{self.pk} for '{self.event.title}'"


class EventInvitation(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending"
        ACCEPTED = "accepted"
        DECLINED = "declined"

    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name="invitations"
    )
    user = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="event_invitations"
    )
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("event", "user")

    def __str__(self):
        return f"{self.user} invited to '{self.event.title}'"


class FAQQuestion(models.Model):
    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name="faq_questions"
    )
    question_text = models.TextField()
    answer_text = models.TextField()
    position = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ("position",)

    def __str__(self):
        return self.question_text[:50]
