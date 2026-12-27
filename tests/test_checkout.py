import unittest
from unittest.mock import patch

from shop.checkout import PRICES, checkout


class CheckoutTest(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)

    def test_bundle_takes_300_off_total_only(self):
        self.assertEqual(
            checkout([("mug", 1), ("tee", 1)]),
            {"items": 3700, "shipping": 495, "discount": 300, "total": 3895},
        )

    def test_bundle_discount_applies_once_per_cart(self):
        for cart in (
            [("mug", 2), ("tee", 3)],
            [("mug", 1), ("tee", 1), ("mug", 1), ("tee", 1)],
        ):
            with self.subTest(cart=cart):
                self.assertEqual(checkout(cart)["discount"], 300)

    def test_shipping_is_decided_before_the_discount(self):
        # No cart at current prices has a subtotal that the discount takes
        # below the threshold, so set a price that gives one.
        with patch.dict(PRICES, {"mug": 2600}):
            self.assertEqual(
                checkout([("mug", 1), ("tee", 1)]),
                {"items": 5100, "shipping": 0, "discount": 300, "total": 4800},
            )

    def test_carts_without_the_bundle_are_unchanged(self):
        for cart, items, shipping in (
            ([], 0, 495),
            ([("mug", 2)], 2400, 495),
            ([("tee", 1), ("poster", 1)], 3500, 495),
            ([("mug", 1), ("tee", 0)], 1200, 495),
            ([("mug", 0), ("tee", 3)], 7500, 0),
        ):
            with self.subTest(cart=cart):
                self.assertEqual(
                    checkout(cart),
                    {
                        "items": items,
                        "shipping": shipping,
                        "discount": 0,
                        "total": items + shipping,
                    },
                )

    def test_cart_may_be_an_iterator(self):
        self.assertEqual(checkout(iter([("mug", 1), ("tee", 1)]))["total"], 3895)


if __name__ == "__main__":
    unittest.main()
