from django.db import models
from django.utils import timezone


class Coupon(models.Model):
    class Kind(models.TextChoices):
        PERCENT = "percent", "Percent off"
        FLAT = "flat", "Flat amount off"

    code = models.CharField(max_length=30, unique=True)
    description = models.CharField(max_length=200, blank=True)
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.PERCENT)
    value = models.DecimalField(max_digits=8, decimal_places=2)          # 20 = 20% or ₹20
    max_discount = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)  # cap for percent coupons
    min_subtotal = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    valid_from = models.DateTimeField(default=timezone.now)
    valid_until = models.DateTimeField()
    usage_limit = models.PositiveIntegerField(null=True, blank=True)     # total uses allowed, blank = unlimited
    per_user_limit = models.PositiveSmallIntegerField(default=1)
    is_active = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        self.code = self.code.strip().upper()       # codes are not case-sensitive
        super().save(*args, **kwargs)

    def __str__(self):
        return self.code