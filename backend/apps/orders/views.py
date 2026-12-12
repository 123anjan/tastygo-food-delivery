from rest_framework import mixins, permissions, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from django.db import transaction
from django.conf import settings
from .payments import (
    complete_demo_payment,
    is_razorpay_test_mode_configured,
    verify_razorpay_payment,
)
from .models import Order
from .serializers import (
    OrderCreateSerializer,
    OrderSerializer,
    PaymentVerificationSerializer,
    QuoteSerializer,
)
from .services import create_demo_order, create_online_order, quote_order


class OrderViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = OrderSerializer

    def get_queryset(self):
        qs = Order.objects.select_related("restaurant").prefetch_related("items")
        return qs if self.request.user.is_staff else qs.filter(user=self.request.user)

    @action(detail=False, methods=["get"], url_path="payment-config")
    def payment_config(self, request):
        return Response(
            {
                "razorpay_enabled": is_razorpay_test_mode_configured(),
                "demo_enabled": settings.DEBUG,
            }
        )

    def create(self, request, *args, **kwargs):
        serializer = OrderCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        if serializer.validated_data["payment_method"] == Order.PaymentMethod.ONLINE:
            order_data = dict(serializer.validated_data)
            order_data.pop("payment_method")
            order, payment = create_online_order(user=request.user, **order_data)
            return Response(
                {"order": OrderSerializer(order).data, "payment": payment},
                status=201,
            )
        if serializer.validated_data["payment_method"] == Order.PaymentMethod.DEMO:
            order_data = dict(serializer.validated_data)
            order_data.pop("payment_method")
            order = create_demo_order(user=request.user, **order_data)
            return Response({"order": OrderSerializer(order).data}, status=201)
        order = serializer.save()
        return Response(OrderSerializer(order).data, status=201)

    @action(detail=False, methods=["post"])
    def quote(self, request):
        """POST /api/orders/quote/ -> the real bill (with coupon) before the customer pays."""
        s = QuoteSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        q = quote_order(
            user=request.user,
            restaurant=s.validated_data["restaurant"],
            items=s.validated_data["items"],
            coupon_code=s.validated_data.get("coupon_code", ""),
        )
        return Response({
            "subtotal": q["subtotal"], "discount": q["discount"],
            "discount_label": q["discount_label"],
            "discount_percent": q["discount_percent"],
            "delivery_fee": q["delivery_fee"], "tax": q["tax"], "total": q["total"],
            "coupon_code": q["coupon"].code if q["coupon"] else "",
        })

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        order = self.get_object()
        if order.status not in (Order.Status.PLACED, Order.Status.PENDING_PAYMENT):
            return Response({"detail": "This order can no longer be cancelled."}, status=400)
        order.status = Order.Status.CANCELLED
        order.save(update_fields=["status", "updated_at"])
        return Response(OrderSerializer(order).data)

    @action(detail=True, methods=["post"], url_path="verify-payment")
    def verify_payment(self, request, pk=None):
        serializer = PaymentVerificationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        with transaction.atomic():
            order_id = self.get_object().pk
            order = Order.objects.select_for_update().get(pk=order_id)
            verify_razorpay_payment(order, **serializer.validated_data)
        return Response(OrderSerializer(order).data)

    @action(detail=True, methods=["post"], url_path="demo-payment")
    def demo_payment(self, request, pk=None):
        if not settings.DEBUG:
            raise ValidationError("Demo payments are only available in development.")
        with transaction.atomic():
            order_id = self.get_object().pk
            order = Order.objects.select_for_update().get(pk=order_id)
            complete_demo_payment(order)
        return Response(OrderSerializer(order).data)

    @action(detail=True, methods=["patch"], url_path="status",
            permission_classes=[permissions.IsAdminUser])
    def update_status(self, request, pk=None):
        order = self.get_object()
        new = request.data.get("status")
        if new not in Order.ALLOWED_NEXT[order.status]:
            return Response({"detail": f"Cannot move from {order.status} to {new}."}, status=400)
        order.status = new
        if new == Order.Status.DELIVERED and order.payment_method == Order.PaymentMethod.COD:
            order.is_paid = True
        order.save(update_fields=["status", "is_paid", "updated_at"])
        return Response(OrderSerializer(order).data)