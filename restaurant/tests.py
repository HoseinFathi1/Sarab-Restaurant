from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from menu.models import Category, MenuItem

from .models import ContactMessage


class HomePageTests(TestCase):
    def test_featured_dishes_are_shown(self):
        category = Category.objects.create(name="Pasta")
        MenuItem.objects.create(
            category=category,
            name="Truffle Pasta",
            price=Decimal("16.99"),
            is_featured=True,
        )
        response = self.client.get(reverse("restaurant:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Truffle Pasta")


class ContactTests(TestCase):
    def test_valid_message_is_stored(self):
        response = self.client.post(
            reverse("restaurant:contact"),
            {
                "name": "Sara",
                "email": "sara@example.com",
                "subject": "Catering",
                "message": "Could you cater a party of thirty people?",
            },
        )
        self.assertRedirects(response, reverse("restaurant:contact"))
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_short_message_is_rejected(self):
        response = self.client.post(
            reverse("restaurant:contact"),
            {"name": "Sara", "email": "sara@example.com", "subject": "Hi", "message": "short"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("message", response.context["form"].errors)
        self.assertEqual(ContactMessage.objects.count(), 0)


class SeoTests(TestCase):
    def test_robots_txt_points_to_sitemap(self):
        response = self.client.get(reverse("restaurant:robots"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/plain")
        self.assertContains(response, "Sitemap:")
        self.assertContains(response, "Disallow: /admin/")

    def test_sitemap_includes_available_dishes(self):
        category = Category.objects.create(name="Desserts")
        item = MenuItem.objects.create(category=category, name="Lava Cake", price=Decimal("8.99"))
        response = self.client.get(reverse("sitemap"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, item.get_absolute_url())
