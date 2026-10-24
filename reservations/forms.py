from datetime import datetime, time, timedelta

from django import forms
from django.utils import timezone

from core.forms import StyledFormMixin

from .models import Reservation

OPENING_TIME = time(9, 0)
LAST_SEATING_TIME = time(22, 0)
MIN_LEAD_TIME = timedelta(hours=2)
MAX_DAYS_AHEAD = 60


class ReservationForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Reservation
        fields = ("name", "email", "phone_number", "date", "time", "party_size", "notes")
        labels = {"phone_number": "Phone number"}
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "time": forms.TimeInput(attrs={"type": "time", "step": 900}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def clean(self):
        cleaned_data = super().clean()
        date = cleaned_data.get("date")
        reservation_time = cleaned_data.get("time")
        if date is None or reservation_time is None:
            return cleaned_data

        now = timezone.localtime()
        if date > now.date() + timedelta(days=MAX_DAYS_AHEAD):
            self.add_error("date", f"Reservations can be made up to {MAX_DAYS_AHEAD} days in advance.")
        if not OPENING_TIME <= reservation_time <= LAST_SEATING_TIME:
            self.add_error("time", "We take reservations between 9:00 AM and 10:00 PM.")

        requested_at = timezone.make_aware(datetime.combine(date, reservation_time))
        if requested_at < now + MIN_LEAD_TIME:
            self.add_error("time", "Please book at least two hours in advance.")
        return cleaned_data
