from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("menu/", include("menu.urls")),
    path("reservations/", include("reservations.urls")),
    path("orders/", include("orders.urls")),
    path("", include("restaurant.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
