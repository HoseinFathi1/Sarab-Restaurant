from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from restaurant.sitemaps import sitemaps

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("menu/", include("menu.urls")),
    path("reservations/", include("reservations.urls")),
    path("orders/", include("orders.urls")),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap"),
    path("", include("restaurant.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
