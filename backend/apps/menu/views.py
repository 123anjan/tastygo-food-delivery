from rest_framework import permissions, viewsets
from .models import Category, Dish, Restaurant
from .serializers import (
    CategorySerializer,
    DishSearchSerializer,
    DishSerializer,
    RestaurantDetailSerializer,
    RestaurantListSerializer,
)


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None


class RestaurantViewSet(viewsets.ReadOnlyModelViewSet):
    """
    GET /api/restaurants/?search=biryani&cuisine=Indian&ordering=-rating&page=2
    GET /api/restaurants/<slug>/   (includes the full menu)
    """
    queryset = Restaurant.objects.all()
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"
    filterset_fields = ["cuisine", "is_open"]
    search_fields = [
        "name",
        "cuisine",
        "dishes__name",
        "dishes__category__name",
    ]  # Searching a dish or category name finds its restaurant.
    ordering_fields = ["rating", "delivery_time_min", "delivery_fee"]
    ordering = ["-rating"]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.action == "retrieve":
            qs = qs.prefetch_related("dishes__category")      # avoids one DB query per dish
        return qs

    def get_serializer_class(self):
        return RestaurantDetailSerializer if self.action == "retrieve" else RestaurantListSerializer


class DishViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Dish.objects.select_related("restaurant", "category")
    serializer_class = DishSerializer
    permission_classes = [permissions.AllowAny]
    filterset_fields = {
        "is_veg": ["exact"],
        "is_popular": ["exact"],
        "category__slug": ["exact"],
        "restaurant__slug": ["exact"],
        "restaurant__cuisine": ["exact"],
    }
    search_fields = ["name", "description", "category__name"]
    ordering_fields = ["price", "name"]

    def get_serializer_class(self):
        if self.action == "list" and self.request.query_params.get("search"):
            return DishSearchSerializer
        return DishSerializer