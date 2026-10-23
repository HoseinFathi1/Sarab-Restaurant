from django.urls import path

from . import views

app_name = "menu"

urlpatterns = [
    path("", views.MenuItemListView.as_view(), name="list"),
    path("<slug:slug>/", views.MenuItemDetailView.as_view(), name="detail"),
]
