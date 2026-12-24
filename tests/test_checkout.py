import unittest
from unittest import mock

from shop.checkout import checkout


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
        result = checkout([("mug", 2), ("tee", 3), ("mug", 1)])
        self.assertEqual(result["discount"], 300)
        self.assertEqual(result["items"], 3600 + 7500)
        self.assertEqual(result["total"], result["items"] + result["shipping"] - 300)

    def test_discount_applies_to_one_shot_iterable_cart(self):
        result = checkout(iter([("mug", 1), ("tee", 1)]))
        self.assertEqual(result["discount"], 300)
        self.assertEqual(result["total"], 3895)

    def test_shipping_decided_on_items_before_discount(self):
        prices = {"mug": 1200, "tee": 3900, "poster": 1000}
        with mock.patch.dict("shop.checkout.PRICES", prices):
            result = checkout([("mug", 1), ("tee", 1)])
        self.assertEqual(result["items"], 5100)
        self.assertEqual(result["shipping"], 0)
        self.assertEqual(result["discount"], 300)
        self.assertEqual(result["total"], 4800)

    def test_carts_without_bundle_are_unchanged(self):
        cases = {
            "mug only": ([("mug", 1)], 1200, 495),
            "tee only": ([("tee", 2)], 5000, 495),
            "poster only": ([("poster", 6)], 6000, 0),
            "empty": ([], 0, 495),
            "tee quantity zero": ([("mug", 1), ("tee", 0)], 1200, 495),
            "mug quantity zero": ([("mug", 0), ("tee", 1), ("poster", 1)], 3500, 495),
        }
        for name, (cart, items, shipping) in cases.items():
            with self.subTest(name):
                self.assertEqual(
                    checkout(cart),
                    {"items": items, "shipping": shipping, "discount": 0,
                     "total": items + shipping},
                )


if __name__ == "__main__":
    unittest.main()
