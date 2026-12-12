from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from django.urls import include, path, re_path
from django.views.decorators.cache import cache_control
from django.views.static import serve

from cna_clone.health import healthz
from search.views import search
from wagtail import urls as wagtail_urls
from wagtail.admin import urls as wagtailadmin_urls
from wagtail.documents import urls as wagtaildocs_urls

urlpatterns = [
    path("healthz/", healthz, name="healthz"),
    path("django-admin/", admin.site.urls),
    path("admin/", include(wagtailadmin_urls)),
    path("documents/", include(wagtaildocs_urls)),
    path("search/", search, name="search"),
    path("", include(wagtail_urls)),
]

if settings.DEBUG:
    urlpatterns += staticfiles_urlpatterns()
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
else:
    # Uploads arrive at runtime on the persistent disk, so they cannot be part
    # of the static manifest WhiteNoise serves at build time. Rendition names
    # embed the source hash, which makes long-lived caching safe.
    urlpatterns += [
        re_path(
            r"^media/(?P<path>.*)$",
            cache_control(public=True, max_age=31536000, immutable=True)(serve),
            {"document_root": settings.MEDIA_ROOT},
        )
    ]
