from django.utils import timezone
from rest_framework.exceptions import ValidationError
from apps.common.money import money
from .models import Coupon


def calculate_discount(coupon, subtotal):
    if coupon.kind == Coupon.Kind.PERCENT:
        discount = money(subtotal * coupon.value / 100)
        if coupon.max_discount is not None:
            discount = min(discount, coupon.max_discount)
    else:
        discount = coupon.value
    return min(discount, subtotal)          # a discount can never exceed the food total


def apply_coupon(code, user, subtotal):
    """Check every rule. Returns (coupon, discount) or raises a friendly error."""
    from apps.orders.models import Order    # imported here to avoid a circular import

    try:
        coupon = Coupon.objects.get(code=code.strip().upper())
    except Coupon.DoesNotExist:
        raise ValidationError({"coupon_code": "This coupon code is not valid."})

    now = timezone.now()
    if not coupon.is_active or not (coupon.valid_from <= now <= coupon.valid_until):
        raise ValidationError({"coupon_code": "This coupon has expired or is not active."})

    if subtotal < coupon.min_subtotal:
        raise ValidationError({"coupon_code": f"Add items worth ₹{coupon.min_subtotal} or more to use this coupon."})

    used = Order.objects.filter(coupon_code=coupon.code).exclude(status="cancelled")
    if coupon.usage_limit is not None and used.count() >= coupon.usage_limit:
        raise ValidationError({"coupon_code": "This coupon has been fully used."})
    if used.filter(user=user).count() >= coupon.per_user_limit:
        raise ValidationError({"coupon_code": "You have already used this coupon."})

    return coupon, calculate_discount(coupon, subtotal)