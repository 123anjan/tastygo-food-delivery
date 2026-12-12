from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(unique=True)
    image_url = models.URLField(blank=True)

    class Meta:
        verbose_name_plural = "categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Restaurant(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    description = models.CharField(max_length=500, blank=True)
    cuisine = models.CharField(max_length=80)                      # e.g. "Indian"
    address = models.CharField(max_length=255, blank=True)
    image_url = models.URLField(blank=True)
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=4.0)
    delivery_time_min = models.PositiveSmallIntegerField(default=30)
    delivery_fee = models.DecimalField(max_digits=6, decimal_places=2, default=30)
    min_order = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    is_open = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Dish(models.Model):
    restaurant = models.ForeignKey(Restaurant, related_name="dishes", on_delete=models.CASCADE)
    category = models.ForeignKey(Category, related_name="dishes", null=True, blank=True,
                                 on_delete=models.SET_NULL)
    name = models.CharField(max_length=120)
    description = models.CharField(max_length=300, blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    image_url = models.URLField(blank=True)
    is_veg = models.BooleanField(default=True)
    is_available = models.BooleanField(default=True)
    is_popular = models.BooleanField(default=False)

    class Meta:
        verbose_name_plural = "dishes"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.restaurant.name})"
