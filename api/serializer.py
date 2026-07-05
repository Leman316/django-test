from django.contrib.auth import get_user_model
from rest_framework import serializers


from api.models import Order, OrderItem, Product

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("first_name", "last_name")


class ProductSerializer(serializers.ModelSerializer):
    in_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = Product
        fields = ("id", "name", "description", "price", "stock", "in_stock")

    def valitatePrice(self, value):
        if value <= 0:
            raise serializers.ValidationError("Price must be higher than 0")


class OrderItemSerializer(serializers.ModelSerializer):

    # product = ProductSerializer(read_only=True)
    product_name = serializers.CharField(source="product.name")
    product_price = serializers.DecimalField(
        max_digits=6, decimal_places=2, source="product.price"
    )
    # product_id = serializers.PrimaryKeyRelatedField(
    #     queryset=Product.objects.all(), source="product", write_only=True
    # )
    # item_subtotal = serializers.DecimalField(
    #     max_digits=10, decimal_places=2, read_only=True
    # )

    class Meta:
        model = OrderItem
        fields = (
            "product_name",
            "product_price",
            "quantity",
            "item_subtotal",
            #  "order",
        )


class OrderSerializer(serializers.ModelSerializer):
    user = serializers.CharField(
        source="user.first_name"
    )  # UserSerializer(read_only=True)
    items = OrderItemSerializer(many=True, read_only=True)
    total_price = serializers.SerializerMethodField(method_name="total")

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
            #   "products",
        )


class ProductInfoSerializer(serializers.Serializer):
    # get all prod, count, max
    products = ProductSerializer(many=True)
    count = serializers.IntegerField()
    max_price = serializers.FloatField()
