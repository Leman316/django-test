from django.contrib.auth import get_user_model
from rest_framework import serializers

from api.models import Order, OrderItem, Product

User = get_user_model()


# Minimal user representation included in order responses.
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("first_name", "last_name")


# Product payload used by product endpoints.
class ProductSerializer(serializers.ModelSerializer):
    # Exposes computed model property as read-only response field.
    in_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = Product
        fields = ("name", "description", "price", "stock", "in_stock")

    # Field-level validation hook for price.
    # Note: DRF expects method name validate_price.
    def valitatePrice(self, value):
        if value <= 0:
            raise serializers.ValidationError("Price must be higher than 0")


# Serializer for each order line item.
class OrderItemSerializer(serializers.ModelSerializer):
    # Flatten selected product fields into each line item.
    product_name = serializers.CharField(source="product.name")
    product_price = serializers.DecimalField(
        max_digits=6, decimal_places=2, source="product.price"
    )

    class Meta:
        model = OrderItem
        fields = (
            "product_name",
            "product_price",
            "quantity",
            "item_subtotal",
        )


# Order payload with nested items and derived total price.
class OrderSerializer(serializers.ModelSerializer):
    # Surface buyer first name directly under "user" in API responses.
    user = serializers.CharField(source="user.first_name")
    items = OrderItemSerializer(many=True, read_only=True)
    total_price = serializers.SerializerMethodField(method_name="total")

    # Sum all line subtotals for the order-level total.
    def total(self, obj):
        order_items = obj.items.all()
        return sum(item.item_subtotal for item in order_items)

    class Meta:
        model = Order
        fields = (
            "order_id",
            "user",
            "items",
            "created_at",
            "status",
            "total_price",
        )


# Composite serializer used by the product info endpoint.
class ProductInfoSerializer(serializers.Serializer):
    products = ProductSerializer(many=True)
    count = serializers.IntegerField()
    max_price = serializers.FloatField()
