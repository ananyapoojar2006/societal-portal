from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView
urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("accounts/", include("django.contrib.auth.urls")),
    path("challenges/", include("challenges.urls")),
    path("", TemplateView.as_view(template_name="home.html"), name="home"),
    path("moderation/", include("authenticity.urls")),
    path("routing/", include("routing.urls")),
    path("universities/", include("universities.urls")),
    path("industry/", include("industry.urls")),
    path("projects/", include("lifecycle.urls")),
    path("notifications/", include("notifications.urls")),
    path("analytics/", include("analytics.urls")),

    # later weeks add their include(...) lines here
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)