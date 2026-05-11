from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    EventTypeViewSet, EventViewSet, EventTopicViewSet,
    EventEditRequestViewSet, EventInvitationViewSet,
    FAQQuestionViewSet,
)

router = DefaultRouter()
router.register("event-types", EventTypeViewSet)
router.register("events", EventViewSet)
router.register("event-topics", EventTopicViewSet)
router.register("event-edit-requests", EventEditRequestViewSet)
router.register("event-invitations", EventInvitationViewSet)
router.register("event-faq-questions", FAQQuestionViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
