from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse

from menu.models import Category, MenuItem

from .models import Order

User = get_user_model()
PASSWORD = "Str0ng-pass-123"


class CartTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        category = Category.objects.create(name="Burgers")
        cls.burger = MenuItem.objects.create(category=category, name="Smash Burger", price=Decimal("10.00"))
        cls.soup = MenuItem.objects.create(
            category=category,
            name="Soup",
            price=Decimal("4.50"),
            is_available=False,
        )

    def test_added_items_are_totalled(self):
        self.client.post(reverse("orders:cart_add", args=[self.burger.pk]), {"quantity": 2})
        response = self.client.get(reverse("orders:cart"))
        self.assertEqual(response.context["total"], Decimal("20.00"))
        self.assertEqual(response.context["cart_item_count"], 2)

    def test_unavailable_dish_cannot_be_added(self):
        response = self.client.post(reverse("orders:cart_add", args=[self.soup.pk]), {"quantity": 1})
        self.assertEqual(response.status_code, 404)

    def test_invalid_quantity_is_ignored(self):
        self.client.post(reverse("orders:cart_add", args=[self.burger.pk]), {"quantity": 0})
        response = self.client.get(reverse("orders:cart"))
        self.assertEqual(response.context["total"], Decimal("0.00"))

    def test_quantity_can_be_updated_and_item_removed(self):
        self.client.post(reverse("orders:cart_add", args=[self.burger.pk]), {"quantity": 3})
        self.client.post(reverse("orders:cart_update", args=[self.burger.pk]), {"quantity": 1})
        self.assertEqual(self.client.get(reverse("orders:cart")).context["total"], Decimal("10.00"))

        self.client.post(reverse("orders:cart_remove", args=[self.burger.pk]))
        self.assertEqual(self.client.get(reverse("orders:cart")).context["total"], Decimal("0.00"))


class CheckoutTests(TestCase):
    def setUp(self):
        category = Category.objects.create(name="Burgers")
        self.burger = MenuItem.objects.create(category=category, name="Smash Burger", price=Decimal("10.00"))
        self.user = User.objects.create_user(
            username="ali",
            email="ali@example.com",
            password=PASSWORD,
            phone_number="5550100",
        )
        self.checkout_data = {"customer_name": "Ali", "phone_number": "5550100", "notes": ""}

    def test_checkout_requires_login(self):
        response = self.client.get(reverse("orders:checkout"))
        self.assertEqual(response.status_code, 302)

    def test_empty_cart_redirects_to_menu(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("orders:checkout"))
        self.assertRedirects(response, reverse("menu:list"))

    def test_checkout_creates_order_and_clears_cart(self):
        self.client.force_login(self.user)
        self.client.post(reverse("orders:cart_add", args=[self.burger.pk]), {"quantity": 2})

        response = self.client.post(reverse("orders:checkout"), self.checkout_data)
        order = Order.objects.get()
        self.assertRedirects(response, order.get_absolute_url())
        self.assertEqual(order.user, self.user)
        self.assertEqual(order.total, Decimal("20.00"))

        item = order.items.get()
        self.assertEqual(item.name, "Smash Burger")
        self.assertEqual(item.quantity, 2)
        self.assertEqual(self.client.get(reverse("orders:cart")).context["total"], Decimal("0.00"))

    def test_price_change_does_not_alter_past_order(self):
        self.client.force_login(self.user)
        self.client.post(reverse("orders:cart_add", args=[self.burger.pk]), {"quantity": 1})
        self.client.post(reverse("orders:checkout"), self.checkout_data)

        self.burger.price = Decimal("99.00")
        self.burger.save()

        item = Order.objects.get().items.get()
        self.assertEqual(item.unit_price, Decimal("10.00"))


class DashboardTests(TestCase):
    def setUp(self):
        self.url = reverse("orders:dashboard")

    def test_anonymous_user_is_redirected_to_login(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)

    def test_user_without_permission_is_forbidden(self):
        user = User.objects.create_user(username="plain", email="plain@example.com", password=PASSWORD)
        self.client.force_login(user)
        self.assertEqual(self.client.get(self.url).status_code, 403)

    def test_summary_excludes_cancelled_orders(self):
        permission = Permission.objects.get(codename="view_order", content_type__app_label="orders")
        staff = User.objects.create_user(username="staff", email="staff@example.com", password=PASSWORD)
        staff.user_permissions.add(permission)
        self.client.force_login(staff)

        Order.objects.create(customer_name="A", phone_number="1", total=Decimal("30.00"))
        Order.objects.create(
            customer_name="B",
            phone_number="2",
            total=Decimal("100.00"),
            status=Order.Status.CANCELLED,
        )

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["order_summary"]["revenue"], Decimal("30.00"))
        self.assertEqual(response.context["order_summary"]["order_count"], 1)
