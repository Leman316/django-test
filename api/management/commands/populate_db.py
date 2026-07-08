import random
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import lorem_ipsum

from api.models import Order, OrderItem, Product, User


# Management command that seeds sample users/products/orders.
# Run with: python manage.py populate_db
class Command(BaseCommand):
    help = "Creates application data"

    def handle(self, *args, **kwargs):
        # Get or create admin user used as owner for seeded orders.
        user = User.objects.filter(username="admin").first()
        if not user:
            user = User.objects.create_superuser(
                username="admin", password="test", email=""
            )

        # Create sample products (name, description, price, stock).
        products = [
            Product(
                name="A Scanner Darkly",
                description=lorem_ipsum.paragraph(),
                price=Decimal("12.99"),
                stock=4,
            ),
            Product(
                name="Coffee Machine",
                description=lorem_ipsum.paragraph(),
                price=Decimal("70.99"),
                stock=6,
            ),
            Product(
                name="Velvet Underground & Nico",
                description=lorem_ipsum.paragraph(),
                price=Decimal("15.99"),
                stock=11,
            ),
            Product(
                name="Enter the Wu-Tang (36 Chambers)",
                description=lorem_ipsum.paragraph(),
                price=Decimal("17.99"),
                stock=2,
            ),
            Product(
                name="Digital Camera",
                description=lorem_ipsum.paragraph(),
                price=Decimal("350.99"),
                stock=4,
            ),
            Product(
                name="Watch",
                description=lorem_ipsum.paragraph(),
                price=Decimal("500.05"),
                stock=0,
            ),
        ]

        # Persist products, then fetch queryset for relation assignment.
        Product.objects.bulk_create(products)
        products = Product.objects.all()

        # Create 3 orders; each order gets 2 random products as line items.
        for _ in range(3):
            order = Order.objects.create(user=user)
            for product in random.sample(list(products), 2):
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=random.randint(1, 3),
                )
