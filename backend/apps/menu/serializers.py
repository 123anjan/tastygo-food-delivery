from rest_framework import serializers
from apps.common.promotions import ORDER_DISCOUNT_PERCENT
from .dish_photos import (
    dish_photo_path,
    dish_photo_url,
    restaurant_photo_path,
    restaurant_photo_url,
)
from .models import Category, Dish, Restaurant


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "slug", "image_url")


class DishSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True, default=None)
    restaurant_name = serializers.CharField(source="restaurant.name", read_only=True)
    restaurant_slug = serializers.CharField(source="restaurant.slug", read_only=True)
    image_url = serializers.SerializerMethodField()
    local_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Dish
        fields = ("id", "name", "description", "price", "image_url", "is_veg", "is_available",
                  "is_popular", "category_name", "restaurant", "restaurant_name", "restaurant_slug",
                  "local_image_url")

    def get_image_url(self, obj):
        category = obj.category.name if obj.category else "Chef Specials"
        return dish_photo_url(
            obj.name,
            category,
            obj.is_veg,
            identity=f"{obj.restaurant_id}:{obj.name}",
        )

    def get_local_image_url(self, obj):
        category = obj.category.name if obj.category else "Chef Specials"
        return dish_photo_path(
            obj.name,
            category,
            obj.is_veg,
            identity=f"{obj.restaurant_id}:{obj.name}",
        )


class RestaurantListSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    local_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Restaurant
        fields = ("id", "name", "slug", "cuisine", "image_url", "local_image_url", "rating",
                  "delivery_time_min", "delivery_fee", "min_order", "is_open")

    def get_image_url(self, obj):
        return restaurant_photo_url(
            obj.name,
            obj.cuisine,
            identity=f"restaurant:{obj.pk}",
        )

    def get_local_image_url(self, obj):
        return restaurant_photo_path(
            obj.name,
            obj.cuisine,
            identity=f"restaurant:{obj.pk}",
        )


class DishSearchSerializer(DishSerializer):
    restaurant_details = RestaurantListSerializer(source="restaurant", read_only=True)
    discount_percent = serializers.SerializerMethodField()

    class Meta(DishSerializer.Meta):
        fields = DishSerializer.Meta.fields + (
            "restaurant_details",
            "discount_percent",
        )

    def get_discount_percent(self, obj):
        return ORDER_DISCOUNT_PERCENT


class RestaurantDetailSerializer(RestaurantListSerializer):
    dishes = DishSerializer(many=True, read_only=True)

    class Meta(RestaurantListSerializer.Meta):
        fields = RestaurantListSerializer.Meta.fields + ("description", "address", "dishes")