from rest_framework import serializers
from apps.accounts.models import Address
from apps.menu.models import Dish, Restaurant
from .models import Order, OrderItem
from .services import place_order


class OrderItemSerializer(serializers.ModelSerializer):
    line_total = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = OrderItem
        fields = ("id", "dish", "name", "price", "quantity", "line_total")


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    restaurant_name = serializers.CharField(source="restaurant.name", read_only=True)
    status_label = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Order
        fields = ("id", "restaurant", "restaurant_name", "status", "status_label", "payment_method",
                  "is_paid", "delivery_name", "delivery_phone", "delivery_address", "delivery_city",
                  "delivery_pincode", "note", "coupon_code", "discount", "subtotal", "delivery_fee",
                  "tax", "total", "items", "created_at")
        read_only_fields = fields


class OrderItemInputSerializer(serializers.Serializer):
    dish = serializers.PrimaryKeyRelatedField(queryset=Dish.objects.select_related("restaurant"))
    quantity = serializers.IntegerField(min_value=1, max_value=20)


class QuoteSerializer(serializers.Serializer):
    """Input for 'what would this cost?'"""
    restaurant = serializers.PrimaryKeyRelatedField(queryset=Restaurant.objects.all())
    items = OrderItemInputSerializer(many=True, allow_empty=False)
    coupon_code = serializers.CharField(required=False, allow_blank=True, max_length=30)


class OrderCreateSerializer(QuoteSerializer):
    """Input for placing the order: everything in a quote, plus address and payment."""
    address = serializers.PrimaryKeyRelatedField(queryset=Address.objects.all())
    payment_method = serializers.ChoiceField(choices=Order.PaymentMethod.choices)
    note = serializers.CharField(required=False, allow_blank=True, max_length=250)

    def validate_address(self, address):
        if address.user_id != self.context["request"].user.id:
            raise serializers.ValidationError("Invalid address.")
        return address

    def create(self, validated_data):
        return place_order(user=self.context["request"].user, **validated_data)


class PaymentVerificationSerializer(serializers.Serializer):
    razorpay_order_id = serializers.CharField(max_length=80)
    razorpay_payment_id = serializers.CharField(max_length=80)
    razorpay_signature = serializers.CharField(max_length=128)