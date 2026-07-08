from django.contrib import admin

from api.models import Order, OrderItem, User


# Shows order items inline on the order admin page
# so each order can be managed with its line items together.
class OrderItemInline(admin.TabularInline):
    model = OrderItem


# Custom order admin that embeds OrderItem rows.
class OrderAdmin(admin.ModelAdmin):
    inlines = [OrderItemInline]


# Register models in Django admin.
admin.site.register(Order, OrderAdmin)
admin.site.register(User)
