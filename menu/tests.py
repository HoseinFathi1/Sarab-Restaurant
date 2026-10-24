from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from .models import Category, MenuItem


class MenuItemModelTests(TestCase):
    def test_slug_is_generated_and_made_unique(self):
        category = Category.objects.create(name="Burgers")
        first = MenuItem.objects.create(category=category, name="Classic Burger", price=Decimal("10.00"))
        second = MenuItem.objects.create(category=category, name="Classic Burger", price=Decimal("11.00"))
        self.assertEqual(first.slug, "classic-burger")
        self.assertEqual(second.slug, "classic-burger-2")


class MenuCatalogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.burgers = Category.objects.create(name="Burgers", display_order=1)
        cls.desserts = Category.objects.create(name="Desserts", display_order=2)
        cls.burger = MenuItem.objects.create(
            category=cls.burgers,
            name="Smash Burger",
            description="Cheddar and onions",
            price=Decimal("12.50"),
        )
        cls.cake = MenuItem.objects.create(
            category=cls.desserts,
            name="Lava Cake",
            description="Chocolate center",
            price=Decimal("7.00"),
        )
        cls.hidden = MenuItem.objects.create(
            category=cls.burgers,
            name="Secret Burger",
            price=Decimal("20.00"),
            is_available=False,
        )

    def test_lists_only_available_items(self):
        response = self.client.get(reverse("menu:list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Smash Burger")
        self.assertNotContains(response, "Secret Burger")

    def test_filters_by_category(self):
        response = self.client.get(reverse("menu:list"), {"category": "desserts"})
        self.assertEqual(list(response.context["items"]), [self.cake])

    def test_search_matches_description(self):
        response = self.client.get(reverse("menu:list"), {"q": "chocolate"})
        self.assertEqual(list(response.context["items"]), [self.cake])

    def test_sorts_by_price(self):
        response = self.client.get(reverse("menu:list"), {"sort": "price_low"})
        self.assertEqual(list(response.context["items"]), [self.cake, self.burger])

    def test_unavailable_dish_detail_returns_404(self):
        response = self.client.get(self.hidden.get_absolute_url())
        self.assertEqual(response.status_code, 404)
