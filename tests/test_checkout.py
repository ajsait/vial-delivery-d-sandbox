import unittest
from unittest import mock

from shop import checkout as checkout_module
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
        result = checkout([("mug", 2), ("tee", 3)])
        self.assertEqual(result["discount"], 300)
        self.assertEqual(result["items"], 9900)
        self.assertEqual(result["total"], 9900 + 0 - 300)

    def test_carts_without_bundle_have_zero_discount(self):
        cases = {
            "mugs only": ([("mug", 2)], 2400, 495),
            "tees only": ([("tee", 1)], 2500, 495),
            "tee quantity zero": ([("mug", 1), ("tee", 0)], 1200, 495),
            "mug quantity zero": ([("mug", 0), ("tee", 3)], 7500, 0),
            "poster and tee": ([("poster", 1), ("tee", 1)], 3500, 495),
        }
        for name, (cart, items, shipping) in cases.items():
            with self.subTest(name):
                self.assertEqual(
                    checkout(cart),
                    {"items": items, "shipping": shipping, "discount": 0,
                     "total": items + shipping},
                )

    def test_one_shot_iterator_cart_gets_discount(self):
        self.assertEqual(
            checkout(iter([("mug", 1), ("tee", 1)])),
            {"items": 3700, "shipping": 495, "discount": 300, "total": 3895},
        )

    def test_shipping_decided_on_pre_discount_items(self):
        # No real cart has items in (5000, 5300], so raise the tee price.
        with mock.patch.dict(checkout_module.PRICES, {"tee": 3900}):
            result = checkout([("mug", 1), ("tee", 1)])
        self.assertEqual(
            result,
            {"items": 5100, "shipping": 0, "discount": 300, "total": 4800},
        )


if __name__ == "__main__":
    unittest.main()
