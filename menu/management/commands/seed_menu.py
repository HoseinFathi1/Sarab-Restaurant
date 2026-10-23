from decimal import Decimal

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand

from menu.models import Category, MenuItem

IMAGE_DIRECTORY = settings.BASE_DIR / "restaurant" / "static" / "restaurant" / "img" / "menu"

SEED_MENU = [
    {
        "name": "Burgers",
        "dishes": [
            {
                "name": "Classic Smash Burger",
                "description": "Double smashed patty, cheddar cheese, caramelized onions, house pickles and our special sauce, made fresh to order on a toasted brioche bun.",
                "price": "14.99",
                "image": "1.jpg",
                "featured": True,
            },
        ],
    },
    {
        "name": "Pizza",
        "dishes": [
            {
                "name": "Margherita Royale",
                "description": "San Marzano tomatoes, fresh buffalo mozzarella, basil leaves and Italian truffle oil on a hand-stretched sourdough base.",
                "price": "19.99",
                "image": "2.jpg",
                "featured": True,
            },
        ],
    },
    {
        "name": "Chicken",
        "dishes": [
            {
                "name": "Nashville Hot Chicken",
                "description": "Extra-crispy fried chicken tossed in a fiery Nashville spice blend, served with honey drizzle and house pickles on a toasted brioche bun.",
                "price": "12.99",
                "image": "3.jpg",
                "featured": True,
            },
        ],
    },
    {
        "name": "Wraps",
        "dishes": [
            {
                "name": "Loaded Fajita Wrap",
                "description": "Grilled chicken strips, sautéed peppers and onions, sour cream, guacamole and salsa wrapped in a warm flour tortilla with melted cheddar.",
                "price": "10.99",
                "image": "4.jpg",
                "featured": False,
            },
        ],
    },
    {
        "name": "Desserts",
        "dishes": [
            {
                "name": "Nutella Lava Cake",
                "description": "Warm molten chocolate cake with a Nutella center, served with vanilla bean ice cream, salted caramel and fresh berries.",
                "price": "8.99",
                "image": "5.jpg",
                "featured": False,
            },
        ],
    },
    {
        "name": "Pasta",
        "dishes": [
            {
                "name": "Truffle Mushroom Pasta",
                "description": "Al dente tagliatelle tossed with wild mushrooms, shaved black truffle, aged parmesan, thyme and a touch of cream.",
                "price": "16.99",
                "image": "6.jpg",
                "featured": False,
            },
        ],
    },
]


class Command(BaseCommand):
    help = "Load demo menu categories and dishes, including their images."

    def handle(self, *args, **options):
        created_count = 0
        for display_order, section in enumerate(SEED_MENU, start=1):
            category, _ = Category.objects.update_or_create(
                name=section["name"],
                defaults={"display_order": display_order},
            )
            for dish in section["dishes"]:
                item, created = MenuItem.objects.get_or_create(
                    name=dish["name"],
                    defaults={
                        "category": category,
                        "description": dish["description"],
                        "price": Decimal(dish["price"]),
                        "is_featured": dish["featured"],
                    },
                )
                if created:
                    created_count += 1
                    self.attach_image(item, dish["image"])
        self.stdout.write(self.style.SUCCESS(f"Menu ready. {created_count} new dishes added."))

    def attach_image(self, item, filename):
        path = IMAGE_DIRECTORY / filename
        if not path.exists():
            return
        with path.open("rb") as image_file:
            item.image.save(path.name, File(image_file), save=True)
