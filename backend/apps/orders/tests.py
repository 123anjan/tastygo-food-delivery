import hashlib
import hmac
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock

from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase, override_settings
from rest_framework.exceptions import ValidationError

from apps.menu.models import Dish, Restaurant
from .models import Order
from .payments import (
    complete_demo_payment,
    is_razorpay_test_mode_configured,
    verify_razorpay_payment,
)


class RazorpayConfigurationTests(SimpleTestCase):
    @override_settings(RAZORPAY_KEY_ID="", RAZORPAY_KEY_SECRET="")
    def test_missing_credentials_disable_razorpay(self):
        self.assertFalse(is_razorpay_test_mode_configured())

    @override_settings(
        RAZORPAY_KEY_ID="rzp_test_example",
        RAZORPAY_KEY_SECRET="test_secret",
    )
    def test_test_credentials_enable_razorpay(self):
        self.assertTrue(is_razorpay_test_mode_configured())

    @override_settings(
        RAZORPAY_KEY_ID="rzp_live_example",
        RAZORPAY_KEY_SECRET="test_secret",
    )
    def test_live_credentials_do_not_enable_razorpay(self):
        self.assertFalse(is_razorpay_test_mode_configured())


class RazorpayPaymentVerificationTests(SimpleTestCase):
    key_secret = "test_secret"
    gateway_order_id = "order_test_123"
    payment_id = "pay_test_456"

    def make_order(self):
        return SimpleNamespace(
            Status=Order.Status,
            razorpay_order_id=self.gateway_order_id,
            razorpay_payment_id="",
            is_paid=False,
            status=Order.Status.PENDING_PAYMENT,
            save=Mock(),
        )

    def signature(self, order_id=None):
        message = f"{order_id or self.gateway_order_id}|{self.payment_id}".encode()
        return hmac.new(
            self.key_secret.encode(), message, hashlib.sha256
        ).hexdigest()

    @override_settings(
        RAZORPAY_KEY_ID="rzp_test_example",
        RAZORPAY_KEY_SECRET=key_secret,
    )
    def test_valid_signature_marks_order_paid(self):
        order = self.make_order()

        verify_razorpay_payment(
            order,
            razorpay_order_id=self.gateway_order_id,
            razorpay_payment_id=self.payment_id,
            razorpay_signature=self.signature(),
        )

        self.assertTrue(order.is_paid)
        self.assertEqual(order.razorpay_payment_id, self.payment_id)
        self.assertEqual(order.status, Order.Status.PLACED)
        order.save.assert_called_once()

    @override_settings(
        RAZORPAY_KEY_ID="rzp_test_example",
        RAZORPAY_KEY_SECRET=key_secret,
    )
    def test_invalid_signature_does_not_mark_order_paid(self):
        order = self.make_order()

        with self.assertRaises(ValidationError):
            verify_razorpay_payment(
                order,
                razorpay_order_id=self.gateway_order_id,
                razorpay_payment_id=self.payment_id,
                razorpay_signature="invalid",
            )

        self.assertFalse(order.is_paid)
        order.save.assert_not_called()

    @override_settings(
        RAZORPAY_KEY_ID="rzp_test_example",
        RAZORPAY_KEY_SECRET=key_secret,
    )
    def test_payment_for_another_order_is_rejected(self):
        order = self.make_order()

        with self.assertRaises(ValidationError):
            verify_razorpay_payment(
                order,
                razorpay_order_id="order_test_other",
                razorpay_payment_id=self.payment_id,
                razorpay_signature=self.signature("order_test_other"),
            )

        self.assertFalse(order.is_paid)
        order.save.assert_not_called()


class DemoPaymentTests(SimpleTestCase):
    def make_order(self, payment_method=Order.PaymentMethod.DEMO):
        return SimpleNamespace(
            payment_method=payment_method,
            Status=Order.Status,
            is_paid=False,
            status=Order.Status.PENDING_PAYMENT,
            save=Mock(),
        )

    @override_settings(DEBUG=True)
    def test_demo_payment_marks_demo_order_paid_without_gateway(self):
        order = self.make_order()

        complete_demo_payment(order)

        self.assertTrue(order.is_paid)
        self.assertEqual(order.status, Order.Status.PLACED)
        order.save.assert_called_once_with(
            update_fields=["is_paid", "status", "updated_at"]
        )

    @override_settings(DEBUG=False)
    def test_demo_payment_is_rejected_outside_development(self):
        order = self.make_order()

        with self.assertRaises(ValidationError):
            complete_demo_payment(order)

        self.assertFalse(order.is_paid)
        order.save.assert_not_called()

    @override_settings(DEBUG=True)
    def test_demo_payment_cannot_settle_a_real_razorpay_order(self):
        order = self.make_order(payment_method=Order.PaymentMethod.ONLINE)

        with self.assertRaises(ValidationError):
            complete_demo_payment(order)

        self.assertFalse(order.is_paid)
        order.save.assert_not_called()


class AutomaticOrderDiscountTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            email="promotion@example.com",
            password="test-password",
        )
        self.restaurant = Restaurant.objects.create(
            name="Promotion Restaurant",
            slug="promotion-restaurant",
            cuisine="Indian",
            min_order=0,
            delivery_fee=30,
        )
        self.dish = Dish.objects.create(
            restaurant=self.restaurant,
            name="Test dish",
            price=Decimal("100.00"),
        )

    def quote(self):
        from .services import quote_order

        return quote_order(
            user=self.user,
            restaurant=self.restaurant,
            items=[{"dish": self.dish, "quantity": 1}],
        )

    def add_previous_order(self, status):
        return Order.objects.create(
            user=self.user,
            restaurant=self.restaurant,
            payment_method=Order.PaymentMethod.COD,
            status=status,
            delivery_name="Test User",
            delivery_phone="1234567890",
            delivery_address="Test Street",
            delivery_city="Kolkata",
            delivery_pincode="700001",
            subtotal=Decimal("100.00"),
            delivery_fee=Decimal("30.00"),
            tax=Decimal("5.00"),
            total=Decimal("135.00"),
        )

    def test_all_customers_receive_fifty_percent_discount(self):
        first_order_quote = self.quote()
        self.assertEqual(first_order_quote["discount"], Decimal("50.00"))
        self.assertEqual(first_order_quote["discount_percent"], 50)
        self.assertEqual(first_order_quote["total"], Decimal("82.50"))

        self.add_previous_order(Order.Status.PLACED)
        returning_order_quote = self.quote()
        self.assertEqual(returning_order_quote["discount"], Decimal("50.00"))
        self.assertEqual(returning_order_quote["discount_percent"], 50)
        self.assertEqual(returning_order_quote["total"], Decimal("82.50"))

    def test_discount_stays_at_fifty_percent_after_cancelled_and_pending_orders(self):
        self.add_previous_order(Order.Status.CANCELLED)
        self.add_previous_order(Order.Status.PENDING_PAYMENT)

        quote = self.quote()

        self.assertEqual(quote["discount_percent"], 50)
        self.assertEqual(quote["discount"], Decimal("50.00"))
