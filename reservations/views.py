from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views import View
from django.views.generic import CreateView, ListView

from .forms import ReservationForm
from .models import Reservation


class ReservationCreateView(CreateView):
    model = Reservation
    form_class = ReservationForm
    template_name = "reservations/reservation_form.html"

    def get_initial(self):
        initial = super().get_initial()
        user = self.request.user
        if user.is_authenticated:
            initial.update(
                {
                    "name": user.get_full_name() or user.username,
                    "email": user.email,
                    "phone_number": user.phone_number,
                }
            )
        return initial

    def form_valid(self, form):
        if self.request.user.is_authenticated:
            form.instance.user = self.request.user
        messages.success(self.request, "Your table is reserved. We will confirm it shortly.")
        return super().form_valid(form)

    def get_success_url(self):
        if self.request.user.is_authenticated:
            return reverse("reservations:list")
        return reverse("reservations:create")


class ReservationListView(LoginRequiredMixin, ListView):
    model = Reservation
    template_name = "reservations/reservation_list.html"
    context_object_name = "reservations"
    paginate_by = 10

    def get_queryset(self):
        return Reservation.objects.filter(user=self.request.user)


class ReservationCancelView(LoginRequiredMixin, View):
    http_method_names = ["post"]

    def post(self, request, pk):
        reservation = get_object_or_404(Reservation, pk=pk, user=request.user)
        if reservation.is_cancellable:
            reservation.status = Reservation.Status.CANCELLED
            reservation.save(update_fields=["status"])
            messages.success(request, "Your reservation has been cancelled.")
        else:
            messages.error(request, "This reservation can no longer be cancelled.")
        return redirect("reservations:list")
