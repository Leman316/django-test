from django.urls import path
from rest_framework.routers import DefaultRouter

from . import views

# URL routes for API endpoints in this app.
urlpatterns = [
    path("users/", views.UserListView.as_view()),
    path("products/", views.ProductListAPIView.as_view()),
    path("products/info/", views.ProductInfoAPIView.as_view()),
    path("products/create/", views.ProductCreateAPIView.as_view()),
    # path("orders/", views.OrderListAPIView.as_view()),
    # path("user-orders/", views.UserOrderListAPIView.as_view(), name="user-orders"),
    path("products/<int:pk>/", views.ProductDetailAPIView.as_view()),
]


router = DefaultRouter()
router.register("orders", views.OrderViewset)
urlpatterns += router.urls
