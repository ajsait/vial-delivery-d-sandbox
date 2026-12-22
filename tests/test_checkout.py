import unittest
from unittest import mock

from shop.checkout import PRICES, checkout


class CheckoutTest(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)


class BundleDiscountTest(unittest.TestCase):
    def test_mug_and_tee_get_discount(self):
        self.assertEqual(
            checkout([("mug", 1), ("tee", 1)]),
            {"items": 3700, "shipping": 495, "discount": 300, "total": 3895},
        )

    def test_discount_applies_once_per_cart(self):
        result = checkout([("mug", 3), ("tee", 2)])
        self.assertEqual(result["discount"], 300)
        self.assertEqual(result["total"], 8600 + 0 - 300)

    def test_bundle_lines_split_across_cart_entries(self):
        result = checkout([("mug", 1), ("poster", 1), ("tee", 1), ("mug", 1)])
        self.assertEqual(result["discount"], 300)

    def test_one_shot_iterable_cart_gets_discount(self):
        self.assertEqual(
            checkout(iter([("mug", 1), ("tee", 1)])),
            {"items": 3700, "shipping": 495, "discount": 300, "total": 3895},
        )

    def test_carts_without_bundle_get_zero_discount(self):
        cases = {
            "only mugs": ([("mug", 2)], 2400, 495),
            "only tees": ([("tee", 3)], 7500, 0),
            "zero tee": ([("mug", 1), ("tee", 0)], 1200, 495),
            "zero mug": ([("mug", 0), ("tee", 1)], 2500, 495),
            "no mug": ([("tee", 1), ("poster", 1)], 3500, 495),
            "empty": ([], 0, 495),
        }
        for name, (cart, items, shipping) in cases.items():
            with self.subTest(name):
                self.assertEqual(
                    checkout(cart),
                    {
                        "items": items,
                        "shipping": shipping,
                        "discount": 0,
                        "total": items + shipping,
                    },
                )

    def test_shipping_and_items_use_pre_discount_subtotal(self):
        with mock.patch.dict(PRICES, {"mug": 1300, "tee": 3800}):
            result = checkout([("mug", 1), ("tee", 1)])
        self.assertEqual(
            result, {"items": 5100, "shipping": 0, "discount": 300, "total": 4800}
        )


if __name__ == "__main__":
    unittest.main()
