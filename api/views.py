from django.db.models import Max
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, viewsets
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import action
from api.filters import InStockFilterBackend, OrderFilter, ProductFilter
from api.models import Order, Product, User
from api.serializer import (
    OrderSerializer,
    ProductInfoSerializer,
    ProductSerializer,
    OrderCreateSerializer,
    UserSerializer,
)
from rest_framework.generics import GenericAPIView
from rest_framework.viewsets import ModelViewSet


# GET /api/products/ -> list products
# POST /api/products/ -> create product (admin only)
class ProductListAPIView(generics.ListCreateAPIView):
    # queryset = Product.objects.all()
    queryset = Product.objects.order_by("pk")
    serializer_class = ProductSerializer
    filterset_class = ProductFilter

    # Apply multiple filtering/sorting systems together:
    # - DjangoFilterBackend: query param field filters (exact/icontains)
    # - InStockFilterBackend: custom stock>0 filter
    # - SearchFilter: text search in selected fields
    # - OrderingFilter: sort by selected fields
    filter_backends = [
        DjangoFilterBackend,
        InStockFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    search_fields = ["name", "description"]
    ordering_fields = ["price", "stock"]
    pagination_class = PageNumberPagination
    pagination_class.page_size = 15
    pagination_class.page_query_param = "pagenum"
    # pagination_class.page_size_query_param = "size"

    # Allow read for everyone; restrict create to admin users.
    def get_permissions(self):
        self.permission_classes = [AllowAny]
        if self.request.method == "POST":
            self.permission_classes = [IsAdminUser]
        return super().get_permissions()


# Dedicated create endpoint for products.
class ProductCreateAPIView(generics.CreateAPIView):
    model = Product
    serializer_class = ProductSerializer

    # Hook point kept for request debugging/extension.
    def create(self, request, *args, **kwargs):
        print(request.data)
        return super().create(request, *args, **kwargs)


# GET /api/products/<pk>/ -> retrieve
# PUT/PATCH -> update (admin only)
# DELETE -> delete (admin only)
class ProductDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    def get_permissions(self):
        self.permission_classes = [AllowAny]
        if self.request.method in ["PUT", "PATCH", "DELETE"]:
            self.permission_classes = [IsAdminUser]
        return super().get_permissions()


class OrderViewset(viewsets.ModelViewSet):
    queryset = Order.objects.prefetch_related("items__product")
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None
    filterset_class = OrderFilter
    filter_backends = [DjangoFilterBackend]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
        return super().perform_create(serializer)

    def get_serializer_class(self):  # type: ignore
        if self.action == "create" or self.action == "update":
            return OrderCreateSerializer
        return super().get_serializer_class()

    @action(
        detail=False,
        methods=["get"],
        url_path="user-orders",
        permission_classes=[IsAuthenticated],
    )
    def user_order(self, request):
        orders = self.get_queryset().filter(user=request.user)
        serializer = self.get_serializer(orders, many=True)
        return Response(serializer.data)


# Returns all orders in the system.
# Uses prefetch to reduce DB queries for nested order items + products.
# class OrderListAPIView(generics.ListAPIView):
#     queryset = Order.objects.prefetch_related("items__product")
#     serializer_class = OrderSerializer


# # Returns only orders for the currently authenticated user.
# class UserOrderListAPIView(generics.ListAPIView):
#     queryset = Order.objects.prefetch_related("items__product")
#     serializer_class = OrderSerializer
#     permission_classes = [IsAuthenticated]

#     def get_queryset(self):
#         # Start from base queryset and filter by current request user.
#         qs = super().get_queryset()
#         return qs.filter(user=self.request.user)


# Returns a custom aggregate payload:
# products list + total count + max price.
# APIView is used here because response shape is custom, not just a model list.
class ProductInfoAPIView(APIView):
    def get(self, request):
        products = Product.objects.all()
        serializer = ProductInfoSerializer(
            {
                "products": products,
                "count": len(products),
                "max_price": products.aggregate(max_price=Max("price"))["max_price"],
            }
        )
        return Response(serializer.data)


class UserListView(generics.ListAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    pagination_class = None
