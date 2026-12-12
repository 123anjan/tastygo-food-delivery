from decimal import ROUND_HALF_UP, Decimal


def money(value):
    """Round to 2 decimal places, the normal way for currency."""
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)