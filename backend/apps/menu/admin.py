from django.contrib import admin
from .models import Category, Dish, Restaurant


class DishInline(admin.TabularInline):
    model = Dish
    extra = 0


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ("name", "cuisine", "rating", "is_open")
    list_filter = ("cuisine", "is_open")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}
    inlines = [DishInline]


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Dish)
class DishAdmin(admin.ModelAdmin):
    list_display = ("name", "restaurant", "price", "is_veg", "is_available")
    list_filter = ("restaurant", "is_veg", "is_available")
    search_fields = ("name",)
