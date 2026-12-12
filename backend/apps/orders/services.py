from decimal import Decimal
from django.conf import settings
from django.db import transaction
from rest_framework.exceptions import ValidationError
from apps.common.money import money
from apps.common.promotions import ORDER_DISCOUNT_PERCENT, ORDER_DISCOUNT_RATE
from apps.coupons.services import apply_coupon
from .models import Order, OrderItem
from .payments import create_razorpay_order

TAX_RATE = Decimal("0.05")


def quote_order(*, user, restaurant, items, coupon_code=""):
    """
    Work out the bill. Used for the checkout preview AND the real order,
    so the two can never disagree.
    """
    if not restaurant.is_open:
        raise ValidationError("This restaurant is closed right now.")

    subtotal = Decimal("0")
    lines = []
    for item in items:
        dish, qty = item["dish"], item["quantity"]
        if dish.restaurant_id != restaurant.id:
            raise ValidationError(f"{dish.name} is not on {restaurant.name}'s menu.")
        if not dish.is_available:
            raise ValidationError(f"{dish.name} is currently unavailable.")
        subtotal += dish.price * qty
        lines.append((dish, qty))

    if subtotal < restaurant.min_order:
        raise ValidationError(f"Minimum order for this restaurant is ₹{restaurant.min_order}.")

    discount_percent = ORDER_DISCOUNT_PERCENT
    discount_label = f"{discount_percent}% order discount"
    coupon, discount = None, money(subtotal * ORDER_DISCOUNT_RATE)
    if coupon_code and coupon_code.strip():
        candidate_coupon, coupon_discount = apply_coupon(coupon_code, user, subtotal)
        if coupon_discount > discount:
            coupon = candidate_coupon
            discount = coupon_discount
            discount_label = f"Coupon {coupon.code}"

    taxable = subtotal - discount
    tax = money(taxable * TAX_RATE)
    total = taxable + restaurant.delivery_fee + tax
    return {
        "lines": lines, "coupon": coupon, "subtotal": subtotal, "discount": discount,
        "discount_percent": discount_percent,
        "discount_label": discount_label,
        "delivery_fee": restaurant.delivery_fee, "tax": tax, "total": total,
    }


def _save_order(*, user, restaurant, address, payment_method, quote, note, status):
    order = Order.objects.create(
        user=user, restaurant=restaurant, payment_method=payment_method,
        status=status,
        is_paid=False,
        delivery_name=address.full_name, delivery_phone=address.phone,
        delivery_address=address.line1, delivery_city=address.city,
        delivery_pincode=address.pincode, note=note,
        coupon_code=quote["coupon"].code if quote["coupon"] else "",
        discount=quote["discount"], subtotal=quote["subtotal"],
        delivery_fee=quote["delivery_fee"], tax=quote["tax"], total=quote["total"],
    )
    OrderItem.objects.bulk_create(
        [
            OrderItem(order=order, dish=dish, name=dish.name, price=dish.price, quantity=qty)
            for dish, qty in quote["lines"]
        ]
    )
    return order


@transaction.atomic
def place_order(*, user, restaurant, address, items, payment_method, note="", coupon_code=""):
    if payment_method != Order.PaymentMethod.COD:
        raise ValidationError("Online orders must be completed through Razorpay checkout.")
    quote = quote_order(user=user, restaurant=restaurant, items=items, coupon_code=coupon_code)
    return _save_order(
        user=user,
        restaurant=restaurant,
        address=address,
        payment_method=Order.PaymentMethod.COD,
        quote=quote,
        note=note,
        status=Order.Status.PLACED,
    )


@transaction.atomic
def create_online_order(*, user, restaurant, address, items, note="", coupon_code=""):
    quote = quote_order(user=user, restaurant=restaurant, items=items, coupon_code=coupon_code)
    order = _save_order(
        user=user,
        restaurant=restaurant,
        address=address,
        payment_method=Order.PaymentMethod.ONLINE,
        quote=quote,
        note=note,
        status=Order.Status.PENDING_PAYMENT,
    )
    payment = create_razorpay_order(order)
    order.razorpay_order_id = payment["razorpay_order_id"]
    order.save(update_fields=["razorpay_order_id", "updated_at"])
    return order, payment


@transaction.atomic
def create_demo_order(*, user, restaurant, address, items, note="", coupon_code=""):
    if not settings.DEBUG:
        raise ValidationError("Demo payments are only available in development.")

    quote = quote_order(user=user, restaurant=restaurant, items=items, coupon_code=coupon_code)
    return _save_order(
        user=user,
        restaurant=restaurant,
        address=address,
        payment_method=Order.PaymentMethod.DEMO,
        quote=quote,
        note=note,
        status=Order.Status.PENDING_PAYMENT,
    )