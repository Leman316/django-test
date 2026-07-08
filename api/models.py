import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models


# Project user model (configured as AUTH_USER_MODEL).
# Extends Django's AbstractUser and customizes local fields.
class User(AbstractUser):
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)


# Sellable product in the catalog.
class Product(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField()
    price = models.DecimalField(max_digits=6, decimal_places=2)
    stock = models.PositiveBigIntegerField()
    image = models.ImageField(upload_to="products/")

    # Convenience flag used by serializers/views.
    @property
    def in_stock(self):
        return self.stock > 0

    def __str__(self):
        return self.name


# Customer order header.
# Products are attached through OrderItem so each row can store quantity.
class Order(models.Model):
    class StatusChoices(models.TextChoices):
        PENDING = "Pending"
        CONFIRMED = "Confirmed"
        CANCELLED = "cancelled"

    order_id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=10, choices=StatusChoices.choices, default=StatusChoices.PENDING
    )
    products = models.ManyToManyField(
        Product, through="OrderItem", related_name="orders"
    )

    def __str__(self):
        return f"order {self.order_id} by {self.user}"


# Line item in an order.
# Uses related_name="items" so order.items can be prefetched/serialized.
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()

    # Derived subtotal for this line (unit price * quantity).
    @property
    def item_subtotal(self):
        return self.product.price * self.quantity
