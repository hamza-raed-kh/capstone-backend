from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import NotificationViewSet, NotificationRecipientViewSet

router = DefaultRouter()
router.register("notifications", NotificationViewSet)
router.register("notification-recipients", NotificationRecipientViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
