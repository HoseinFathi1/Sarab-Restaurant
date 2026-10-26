from decimal import Decimal

from menu.models import MenuItem

CART_SESSION_KEY = "cart"
MAX_QUANTITY_PER_ITEM = 20


class Cart:
    def __init__(self, request):
        self.session = request.session
        self.entries = self.session.get(CART_SESSION_KEY, {})

    def add(self, menu_item, quantity):
        key = str(menu_item.pk)
        current = self.entries.get(key, {}).get("quantity", 0)
        self.entries[key] = {"quantity": min(current + quantity, MAX_QUANTITY_PER_ITEM)}
        self.save()

    def set_quantity(self, menu_item_id, quantity):
        key = str(menu_item_id)
        if quantity <= 0:
            self.entries.pop(key, None)
        else:
            self.entries[key] = {"quantity": min(quantity, MAX_QUANTITY_PER_ITEM)}
        self.save()

    def remove(self, menu_item_id):
        self.entries.pop(str(menu_item_id), None)
        self.save()

    def clear(self):
        self.entries = {}
        self.session.pop(CART_SESSION_KEY, None)

    def save(self):
        self.session[CART_SESSION_KEY] = self.entries
        self.session.modified = True

    def lines(self):
        menu_items = MenuItem.objects.select_related("category").filter(
            pk__in=[int(key) for key in self.entries],
            is_available=True,
        )
        return [
            {
                "item": menu_item,
                "quantity": self.entries[str(menu_item.pk)]["quantity"],
                "line_total": menu_item.price * self.entries[str(menu_item.pk)]["quantity"],
            }
            for menu_item in menu_items
        ]

    def total(self):
        return sum((line["line_total"] for line in self.lines()), Decimal("0.00"))

    @property
    def item_count(self):
        return sum(entry["quantity"] for entry in self.entries.values())
