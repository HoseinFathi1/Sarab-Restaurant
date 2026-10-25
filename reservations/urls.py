from django.urls import path

from . import views

app_name = "reservations"

urlpatterns = [
    path("", views.ReservationCreateView.as_view(), name="create"),
    path("mine/", views.ReservationListView.as_view(), name="list"),
    path("<int:pk>/cancel/", views.ReservationCancelView.as_view(), name="cancel"),
]
