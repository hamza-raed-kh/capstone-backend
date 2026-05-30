from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TeamViewSet, TeamParticipantViewSet, TeamInvitationViewSet

router = DefaultRouter()
router.register("teams", TeamViewSet)
router.register("team-participants", TeamParticipantViewSet)
router.register("team-invitations", TeamInvitationViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
