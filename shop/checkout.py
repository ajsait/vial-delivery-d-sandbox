PRICES = {"mug": 1200, "tee": 2500, "poster": 1000}
SHIPPING_CENTS = 495
FREE_SHIPPING_FROM = 5000


def checkout(cart, member=False):
    """Price a cart of (sku, quantity) pairs. Returns amounts in cents."""
    items = sum(PRICES[sku] * qty for sku, qty in cart)
    shipping = 0 if items > FREE_SHIPPING_FROM else SHIPPING_CENTS
    price = {"items": items, "shipping": shipping, "total": items + shipping}
    if member:
        price["discount"] = items // 10  # 10% of the products, rounded down to whole cents
        price["total"] -= price["discount"]
    return price
