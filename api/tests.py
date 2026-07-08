from django.test import TestCase
from django.urls import reverse
from rest_framework import status

from api.models import Order, User


# Tests for user-scoped order listing endpoint.
class UserOrderTestCase(TestCase):
    def setUp(self):
        # Create two users with separate orders.
        user1 = User.objects.create_user(
            username="user1", password="test", first_name="1"
        )
        user2 = User.objects.create_user(
            username="user2", password="test", first_name="2"
        )

        # Create 4 orders total (2 per user).
        Order.objects.create(user=user1)
        Order.objects.create(user=user1)
        Order.objects.create(user=user2)
        Order.objects.create(user=user2)

    def test_user_order_endpoint_retrieves_only_authenticated_user_order(self):
        # Login as user1 and verify endpoint only returns user1 orders.
        user = User.objects.get(username="user1")
        self.client.force_login(user)
        response = self.client.get(reverse("user-orders"))

        assert response.status_code == 200
        orders = response.json()
        self.assertTrue(all(order["user"] == user.first_name for order in orders))

    def test_user_order_list_unauthenticated(self):
        # Anonymous users should be blocked by IsAuthenticated permission.
        response = self.client.get(reverse("user-orders"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
