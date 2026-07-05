from django.test import TestCase

from api.models import Order, User


class UserOrderTestCase(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username="user1", password="testpass123")
        self.user2 = User.objects.create_user(username="user2", password="testpass123")

        self.orders = [
            Order.objects.create(user=self.user1, total_amount="22.22"),
            Order.objects.create(user=self.user1, total_amount="26.22"),
            Order.objects.create(user=self.user2, total_amount="25.22"),
            Order.objects.create(user=self.user2, total_amount="42.22"),
        ]

    def test_user_order_endpoint_retrieves_only_authenticated_user_order(self):
        user = User.objects.get(username="user1")
        self.client.force_login(user)
