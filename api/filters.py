import django_filters
from rest_framework import filters

from api.models import Order, Product


# Custom DRF filter backend that keeps only in-stock products.
# It can be combined with other backends in a view.
class InStockFilterBackend(filters.BaseFilterBackend):
    def filter_queryset(self, request, queryset, view):
        return queryset.filter(stock__gt=0)


# Django-filter configuration for Product queries.
# Supports exact and partial name matching plus exact price matching.
class ProductFilter(django_filters.FilterSet):
    class Meta:
        model = Product
        fields = {
            "name": ["exact", "icontains"],
            "price": ["exact"],
        }


class OrderFilter(django_filters.FilterSet):
    class Meta:
        model = Order
        fields = {
            "status": ["exact"],
            "created_at": ["lt", "gt", "exact"],
        }
