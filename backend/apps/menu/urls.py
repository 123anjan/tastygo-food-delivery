from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    CategoryViewSet,
    DishViewSet,
    RestaurantViewSet,
)

router = DefaultRouter()
router.register("categories", CategoryViewSet)
router.register("restaurants", RestaurantViewSet)
router.register("dishes", DishViewSet)

urlpatterns = [path("", include(router.urls))]