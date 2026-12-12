import base64
import hashlib
import hmac
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.conf import settings
from rest_framework.exceptions import APIException, ValidationError
from .models import Order

RAZORPAY_API = "https://api.razorpay.com/v1"


def is_razorpay_test_mode_configured():
    return bool(
        settings.RAZORPAY_KEY_ID.startswith("rzp_test_")
        and settings.RAZORPAY_KEY_SECRET
    )


def _test_credentials():
    key_id = settings.RAZORPAY_KEY_ID
    key_secret = settings.RAZORPAY_KEY_SECRET
    if not key_id or not key_secret:
        raise ValidationError(
            "Razorpay test credentials are missing. Configure RAZORPAY_KEY_ID "
            "and RAZORPAY_KEY_SECRET in the backend environment."
        )
    if not key_id.startswith("rzp_test_"):
        raise ValidationError("Only Razorpay test-mode keys are accepted.")
    return key_id, key_secret


def _request_razorpay(path, *, method, payload=None):
    key_id, key_secret = _test_credentials()
    credentials = base64.b64encode(f"{key_id}:{key_secret}".encode()).decode("ascii")
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = Request(
        f"{RAZORPAY_API}/{path}",
        data=data,
        headers={
            "Authorization": f"Basic {credentials}",
            "Content-Type": "application/json",
        },
        method=method,
    )
    try:
        with urlopen(request, timeout=20) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        raise APIException(
            "Razorpay rejected the request. Check the test credentials and try again."
        ) from error
    except (URLError, TimeoutError) as error:
        raise APIException("Could not reach Razorpay. Please try again.") from error
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise APIException("Razorpay returned an invalid response.") from error


def create_razorpay_order(order):
    amount = int(order.total * 100)
    response = _request_razorpay(
        "orders",
        method="POST",
        payload={
            "amount": amount,
            "currency": "INR",
            "receipt": f"tastygo_{order.id}",
            "notes": {"tastygo_order_id": str(order.id)},
        },
    )
    if not isinstance(response, dict):
        raise APIException("Razorpay returned an invalid order.")
    gateway_order_id = response.get("id")
    if (
        not gateway_order_id
        or response.get("amount") != amount
        or response.get("currency") != "INR"
    ):
        raise APIException("Razorpay returned an invalid order.")

    return {
        "key_id": settings.RAZORPAY_KEY_ID,
        "razorpay_order_id": gateway_order_id,
        "amount": amount,
        "currency": "INR",
    }


def verify_razorpay_payment(
    order, *, razorpay_order_id, razorpay_payment_id, razorpay_signature
):
    _, key_secret = _test_credentials()
    if razorpay_order_id != order.razorpay_order_id:
        raise ValidationError("Payment does not match this order.")

    message = f"{order.razorpay_order_id}|{razorpay_payment_id}".encode("utf-8")
    expected_signature = hmac.new(
        key_secret.encode("utf-8"), message, hashlib.sha256
    ).hexdigest()
    if not hmac.compare_digest(expected_signature, razorpay_signature):
        raise ValidationError("Razorpay payment signature is invalid.")

    if order.is_paid:
        if order.razorpay_payment_id == razorpay_payment_id:
            return order
        raise ValidationError("This order has already been paid.")
    if order.status != order.Status.PENDING_PAYMENT:
        raise ValidationError("This order is no longer awaiting payment.")

    order.is_paid = True
    order.razorpay_payment_id = razorpay_payment_id
    order.status = order.Status.PLACED
    order.save(
        update_fields=[
            "is_paid",
            "razorpay_payment_id",
            "status",
            "updated_at",
        ]
    )
    return order


def complete_demo_payment(order):
    if not settings.DEBUG:
        raise ValidationError("Demo payments are only available in development.")
    if order.payment_method != Order.PaymentMethod.DEMO:
        raise ValidationError("This order is not using demo payment.")
    if order.is_paid:
        return order
    if order.status != Order.Status.PENDING_PAYMENT:
        raise ValidationError("This order is no longer awaiting payment.")

    order.is_paid = True
    order.status = Order.Status.PLACED
    order.save(update_fields=["is_paid", "status", "updated_at"])
    return order
