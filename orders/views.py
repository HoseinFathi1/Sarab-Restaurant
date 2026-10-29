from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db import transaction
from django.db.models import Avg, Count, DecimalField, F, Q, Sum
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import View
from django.views.generic import DetailView, FormView, ListView, TemplateView

from menu.models import MenuItem
from reservations.models import Reservation

from .cart import MAX_QUANTITY_PER_ITEM, Cart
from .forms import CartAddForm, CartQuantityForm, CheckoutForm
from .models import Order, OrderItem


def redirect_target(request, default):
    target = request.POST.get("next", "")
    if target and url_has_allowed_host_and_scheme(
        target,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return target
    return default


class CartDetailView(TemplateView):
    template_name = "orders/cart.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        cart = Cart(self.request)
        context["lines"] = cart.lines()
        context["total"] = cart.total()
        return context


class CartAddView(View):
    http_method_names = ["post"]

    def post(self, request, pk):
        menu_item = get_object_or_404(MenuItem, pk=pk, is_available=True)
        form = CartAddForm(request.POST)
        if form.is_valid():
            Cart(request).add(menu_item, form.cleaned_data["quantity"])
            messages.success(request, f"{menu_item.name} added to your cart.")
        else:
            messages.error(request, "Please choose a valid quantity.")
        return redirect(redirect_target(request, reverse("orders:cart")))


class CartUpdateView(View):
    http_method_names = ["post"]

    def post(self, request, pk):
        form = CartQuantityForm(request.POST)
        if form.is_valid():
            Cart(request).set_quantity(pk, form.cleaned_data["quantity"])
        else:
            messages.error(request, f"Quantity must be between 0 and {MAX_QUANTITY_PER_ITEM}.")
        return redirect("orders:cart")


class CartRemoveView(View):
    http_method_names = ["post"]

    def post(self, request, pk):
        Cart(request).remove(pk)
        messages.info(request, "Item removed from your cart.")
        return redirect("orders:cart")


class CheckoutView(LoginRequiredMixin, FormView):
    form_class = CheckoutForm
    template_name = "orders/checkout.html"

    def get(self, request, *args, **kwargs):
        if not Cart(request).item_count:
            messages.info(request, "Your cart is empty.")
            return redirect("menu:list")
        return super().get(request, *args, **kwargs)

    def get_initial(self):
        initial = super().get_initial()
        user = self.request.user
        initial.update(
            {
                "customer_name": user.get_full_name() or user.username,
                "phone_number": user.phone_number,
            }
        )
        return initial

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        cart = Cart(self.request)
        context["lines"] = cart.lines()
        context["total"] = cart.total()
        return context

    def form_valid(self, form):
        cart = Cart(self.request)
        lines = cart.lines()
        if not lines:
            messages.error(self.request, "None of the dishes in your cart are available right now.")
            return redirect("orders:cart")

        with transaction.atomic():
            order = form.save(commit=False)
            order.user = self.request.user
            order.total = sum((line["line_total"] for line in lines), Decimal("0.00"))
            order.save()
            OrderItem.objects.bulk_create(
                [
                    OrderItem(
                        order=order,
                        menu_item=line["item"],
                        name=line["item"].name,
                        unit_price=line["item"].price,
                        quantity=line["quantity"],
                    )
                    for line in lines
                ]
            )
            cart.clear()

        messages.success(self.request, f"Order #{order.pk} has been placed. Thank you!")
        return redirect(order.get_absolute_url())


class OrderListView(LoginRequiredMixin, ListView):
    model = Order
    template_name = "orders/order_list.html"
    context_object_name = "orders"
    paginate_by = 10

    def get_queryset(self):
        return (
            Order.objects.filter(user=self.request.user)
            .annotate(item_count=Sum("items__quantity"))
        )


class OrderDetailView(LoginRequiredMixin, DetailView):
    model = Order
    template_name = "orders/order_detail.html"
    context_object_name = "order"

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related("items")


class DashboardView(PermissionRequiredMixin, TemplateView):
    permission_required = "orders.view_order"
    template_name = "orders/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.localdate()
        active_orders = Order.objects.exclude(status=Order.Status.CANCELLED)
        money_field = DecimalField(max_digits=12, decimal_places=2)

        context["order_summary"] = active_orders.aggregate(
            revenue=Sum("total"),
            average_ticket=Avg("total"),
            order_count=Count("id"),
        )
        context["status_breakdown"] = (
            Order.objects.values("status")
            .annotate(count=Count("id"))
            .order_by("status")
        )
        context["top_items"] = (
            OrderItem.objects.exclude(order__status=Order.Status.CANCELLED)
            .values("name")
            .annotate(
                sold=Sum("quantity"),
                revenue=Sum(F("unit_price") * F("quantity"), output_field=money_field),
            )
            .order_by("-sold", "name")[:5]
        )
        context["todays_reservations"] = (
            Reservation.objects.filter(date=today)
            .exclude(status=Reservation.Status.CANCELLED)
            .order_by("time")
        )
        context["upcoming_open_reservations"] = Reservation.objects.filter(
            Q(status=Reservation.Status.PENDING) | Q(status=Reservation.Status.CONFIRMED),
            date__gte=today,
        ).count()
        context["recent_orders"] = (
            Order.objects.select_related("user")
            .annotate(item_count=Sum("items__quantity"))
            .order_by("-created_at")[:5]
        )
        return context
