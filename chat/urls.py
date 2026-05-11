from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ChannelViewSet, MessageViewSet

router = DefaultRouter()
router.register("chat-channels", ChannelViewSet)
router.register("chat-messages", MessageViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
