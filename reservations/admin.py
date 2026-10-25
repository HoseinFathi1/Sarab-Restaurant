from django.contrib import admin

from .models import Reservation


@admin.action(description="Confirm selected reservations")
def confirm_reservations(modeladmin, request, queryset):
    updated = queryset.exclude(status=Reservation.Status.CANCELLED).update(
        status=Reservation.Status.CONFIRMED,
    )
    modeladmin.message_user(request, f"{updated} reservation(s) confirmed.")


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ("name", "date", "time", "party_size", "status", "phone_number", "user")
    list_editable = ("status",)
    list_filter = ("status", "date", "party_size")
    list_select_related = ("user",)
    search_fields = ("name", "email", "phone_number")
    date_hierarchy = "date"
    actions = [confirm_reservations]
