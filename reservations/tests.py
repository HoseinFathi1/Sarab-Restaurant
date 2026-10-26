from datetime import time, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .forms import ReservationForm
from .models import Reservation

User = get_user_model()


def future_date(days=3):
    return timezone.localdate() + timedelta(days=days)


def booking_data(**overrides):
    data = {
        "name": "Sara",
        "email": "sara@example.com",
        "phone_number": "5550100",
        "date": future_date().isoformat(),
        "time": "19:00",
        "party_size": 2,
        "notes": "",
    }
    data.update(overrides)
    return data


class ReservationFormTests(TestCase):
    def test_valid_booking_passes(self):
        form = ReservationForm(data=booking_data())
        self.assertTrue(form.is_valid(), form.errors)

    def test_rejects_time_outside_opening_hours(self):
        form = ReservationForm(data=booking_data(time="23:30"))
        self.assertIn("time", form.errors)

    def test_rejects_past_date(self):
        yesterday = timezone.localdate() - timedelta(days=1)
        form = ReservationForm(data=booking_data(date=yesterday.isoformat()))
        self.assertIn("time", form.errors)

    def test_rejects_date_beyond_booking_window(self):
        too_far = timezone.localdate() + timedelta(days=61)
        form = ReservationForm(data=booking_data(date=too_far.isoformat()))
        self.assertIn("date", form.errors)

    def test_rejects_party_larger_than_limit(self):
        form = ReservationForm(data=booking_data(party_size=13))
        self.assertIn("party_size", form.errors)


class ReservationViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="ali", email="ali@example.com", password="Str0ng-pass-123")

    def test_guest_can_book_without_account(self):
        response = self.client.post(reverse("reservations:create"), booking_data())
        self.assertRedirects(response, reverse("reservations:create"))
        reservation = Reservation.objects.get()
        self.assertIsNone(reservation.user)
        self.assertEqual(reservation.status, Reservation.Status.PENDING)

    def test_logged_in_booking_is_linked_to_user(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("reservations:create"), booking_data())
        self.assertRedirects(response, reverse("reservations:list"))
        self.assertEqual(Reservation.objects.get().user, self.user)

    def test_list_requires_login(self):
        response = self.client.get(reverse("reservations:list"))
        self.assertEqual(response.status_code, 302)

    def test_user_can_cancel_own_reservation(self):
        reservation = Reservation.objects.create(
            user=self.user,
            name="Ali",
            email="ali@example.com",
            phone_number="5550100",
            date=future_date(),
            time=time(19, 0),
            party_size=2,
        )
        self.client.force_login(self.user)
        response = self.client.post(reverse("reservations:cancel", args=[reservation.pk]))
        self.assertRedirects(response, reverse("reservations:list"))
        reservation.refresh_from_db()
        self.assertEqual(reservation.status, Reservation.Status.CANCELLED)

    def test_cancel_rejects_get_requests(self):
        reservation = Reservation.objects.create(
            user=self.user,
            name="Ali",
            email="ali@example.com",
            phone_number="5550100",
            date=future_date(),
            time=time(19, 0),
            party_size=2,
        )
        self.client.force_login(self.user)
        response = self.client.get(reverse("reservations:cancel", args=[reservation.pk]))
        self.assertEqual(response.status_code, 405)

    def test_user_cannot_cancel_another_users_reservation(self):
        other = User.objects.create_user(username="other", email="other@example.com", password="Str0ng-pass-123")
        reservation = Reservation.objects.create(
            user=other,
            name="Other",
            email="other@example.com",
            phone_number="5550199",
            date=future_date(),
            time=time(19, 0),
            party_size=2,
        )
        self.client.force_login(self.user)
        response = self.client.post(reverse("reservations:cancel", args=[reservation.pk]))
        self.assertEqual(response.status_code, 404)
