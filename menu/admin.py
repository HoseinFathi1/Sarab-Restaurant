from django.contrib import admin

from .models import Category, MenuItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "display_order")
    list_editable = ("display_order",)
    search_fields = ("name",)
    readonly_fields = ("slug",)


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "is_available", "is_featured", "created_at")
    list_filter = ("category", "is_available", "is_featured")
    list_editable = ("price", "is_available", "is_featured")
    list_select_related = ("category",)
    search_fields = ("name", "description")
    readonly_fields = ("slug", "created_at")
