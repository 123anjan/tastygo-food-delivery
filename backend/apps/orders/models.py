from django.conf import settings
from django.db import models
from apps.menu.models import Dish, Restaurant


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING_PAYMENT = "pending_payment", "Payment pending"
        PLACED = "placed", "Placed"
        CONFIRMED = "confirmed", "Confirmed"
        PREPARING = "preparing", "Preparing"
        OUT_FOR_DELIVERY = "out_for_delivery", "Out for delivery"
        DELIVERED = "delivered", "Delivered"
        CANCELLED = "cancelled", "Cancelled"

    class PaymentMethod(models.TextChoices):
        COD = "cod", "Cash on delivery"
        ONLINE = "online", "Online payment (Razorpay test)"
        DEMO = "demo", "Razorpay demo (simulated)"

    # which status may follow which (prevents jumping from "placed" straight to "delivered")
    ALLOWED_NEXT = {
        "pending_payment": ["cancelled"],
        "placed": ["confirmed", "cancelled"],
        "confirmed": ["preparing", "cancelled"],
        "preparing": ["out_for_delivery"],
        "out_for_delivery": ["delivered"],
        "delivered": [],
        "cancelled": [],
    }

    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="orders", on_delete=models.PROTECT)
    restaurant = models.ForeignKey(Restaurant, related_name="orders", on_delete=models.PROTECT)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PLACED)
    payment_method = models.CharField(max_length=10, choices=PaymentMethod.choices)
    is_paid = models.BooleanField(default=False)
    razorpay_order_id = models.CharField(max_length=80, blank=True, default="")
    razorpay_payment_id = models.CharField(max_length=80, blank=True, default="")

    # address is COPIED so editing/deleting a saved address never changes old orders
    delivery_name = models.CharField(max_length=100)
    delivery_phone = models.CharField(max_length=15)
    delivery_address = models.CharField(max_length=255)
    delivery_city = models.CharField(max_length=80)
    delivery_pincode = models.CharField(max_length=10)
    note = models.CharField(max_length=250, blank=True)

    coupon_code = models.CharField(max_length=30, blank=True, default="")
    discount = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    delivery_fee = models.DecimalField(max_digits=8, decimal_places=2)
    tax = models.DecimalField(max_digits=8, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Order #{self.pk} ({self.status})"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    dish = models.ForeignKey(Dish, null=True, on_delete=models.SET_NULL)
    name = models.CharField(max_length=120)                      # snapshot
    price = models.DecimalField(max_digits=8, decimal_places=2)  # snapshot
    quantity = models.PositiveSmallIntegerField()

    @property
    def line_total(self):
        return self.price * self.quantity