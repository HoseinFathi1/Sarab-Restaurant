from django.urls import path

from . import views

app_name = "orders"

urlpatterns = [
    path("", views.OrderListView.as_view(), name="list"),
    path("<int:pk>/", views.OrderDetailView.as_view(), name="detail"),
    path("cart/", views.CartDetailView.as_view(), name="cart"),
    path("cart/add/<int:pk>/", views.CartAddView.as_view(), name="cart_add"),
    path("cart/update/<int:pk>/", views.CartUpdateView.as_view(), name="cart_update"),
    path("cart/remove/<int:pk>/", views.CartRemoveView.as_view(), name="cart_remove"),
    path("checkout/", views.CheckoutView.as_view(), name="checkout"),
    path("dashboard/", views.DashboardView.as_view(), name="dashboard"),
]
