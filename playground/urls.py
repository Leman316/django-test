from django.urls import path, include
from . import views
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r"items", views.ItemViewSet)


urlpatterns = [
    path("hello/", views.say_hello),
    path("api/", include(router.urls)),
]
