from django.contrib import admin

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    fields = ("name", "unit_price", "quantity")
    readonly_fields = ("name", "unit_price", "quantity")
    extra = 0
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.action(description="Mark selected orders as preparing")
def mark_preparing(modeladmin, request, queryset):
    updated = queryset.exclude(
        status__in=[Order.Status.CANCELLED, Order.Status.COMPLETED],
    ).update(status=Order.Status.PREPARING)
    modeladmin.message_user(request, f"{updated} order(s) moved to preparing.")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "customer_name", "phone_number", "status", "total", "created_at")
    list_editable = ("status",)
    list_filter = ("status", "created_at")
    list_select_related = ("user",)
    search_fields = ("customer_name", "phone_number", "user__username")
    readonly_fields = ("user", "total", "created_at")
    inlines = [OrderItemInline]
    actions = [mark_preparing]
