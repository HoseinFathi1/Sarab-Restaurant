from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from menu.models import MenuItem


class StaticViewSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.8

    def items(self):
        return ["restaurant:home", "menu:list", "restaurant:contact"]

    def location(self, item):
        return reverse(item)


class MenuItemSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.6

    def items(self):
        return MenuItem.objects.filter(is_available=True)

    def lastmod(self, obj):
        return obj.created_at


sitemaps = {
    "static": StaticViewSitemap,
    "menu": MenuItemSitemap,
}
