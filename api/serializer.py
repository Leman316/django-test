from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import serializers

from api.models import Order, OrderItem, Product

User = get_user_model()


# Minimal user representation included in order responses.
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        # fields = "__all__"
        # fields = ("username", "email", "is_staff", "is_superuser")
        exclude = ("password", "groups", "user_permissions")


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


class OrderCreateSerializer(serializers.ModelSerializer):
    class OrderItemCreateSerializer(serializers.ModelSerializer):
        class Meta:
            model = OrderItem
            fields = ("product", "quantity")

    order_id = serializers.UUIDField(read_only=True)
    items = OrderItemCreateSerializer(many=True)

    @transaction.atomic
    def update(self, instance, validated_data):
        # If items are provided, replace all existing order items with the new list.
        # If omitted (PATCH), keep existing items unchanged.
        items_data = validated_data.pop("items", None)

        instance.status = validated_data.get("status", instance.status)
        instance.save(update_fields=["status"])

        if items_data is not None:
            instance.items.all().delete()
            OrderItem.objects.bulk_create(
                [OrderItem(order=instance, **item_data) for item_data in items_data]
            )

        return instance

    @transaction.atomic
    def create(self, validated_data):
        items_data = validated_data.pop("items")
        order = Order.objects.create(**validated_data)
        OrderItem.objects.bulk_create(
            [OrderItem(order=order, **item_data) for item_data in items_data]
        )
        return order

    class Meta:
        model = Order
        fields = (
            "order_id",
            "user",
            "items",
            "status",
        )

        extra_kwargs = {"user": {"read_only": True}}


# Order payload with nested items and derived total price.
class OrderSerializer(serializers.ModelSerializer):
    # Surface buyer first name directly under "user" in API responses.
    order_id = serializers.UUIDField(read_only=True)
    # user = serializers.CharField(source="user.first_name")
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
