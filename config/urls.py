from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework import renderers
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView


class SpectacularSchemaView(SpectacularAPIView):
    renderer_classes = [
        renderers.JSONRenderer,
        renderers.BrowsableAPIRenderer,
    ]


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/schema/", SpectacularSchemaView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/", include("topics.urls")),
    path("api/", include("accounts.urls")),
    path("api/", include("events.urls")),
    path("api/", include("teams.urls")),
    path("api/", include("submissions.urls")),
    path("api/", include("notifications.urls")),
    path("api/", include("chat.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += [path("silk/", include("silk.urls", namespace="silk"))]
