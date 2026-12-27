from django.contrib import admin
from django.urls import include, path

# /api/health/ is answered by config.health.HealthCheckMiddleware.
urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("accounts.urls")),
    path("api/journal/", include("journal.urls")),
    path("api/analysis/", include("analysis.urls")),
    path("api/notifications/", include("notifications.urls")),
]
