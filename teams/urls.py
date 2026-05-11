from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TeamViewSet, TeamParticipantViewSet

router = DefaultRouter()
router.register("teams", TeamViewSet)
router.register("team-participants", TeamParticipantViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
