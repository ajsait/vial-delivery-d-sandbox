import unittest
from unittest import mock

from shop.checkout import checkout


class CheckoutTest(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)


class BundleDiscountTest(unittest.TestCase):
    def test_mug_and_tee_get_300_off(self):
        self.assertEqual(
            checkout([("mug", 1), ("tee", 1)]),
            {"items": 3700, "shipping": 495, "discount": 300, "total": 3895},
        )

    def test_accepts_one_shot_iterator(self):
        self.assertEqual(checkout(iter([("mug", 1), ("tee", 1)]))["total"], 3895)

    def test_discount_applies_once_per_cart(self):
        result = checkout([("mug", 3), ("tee", 2), ("mug", 1)])
        self.assertEqual(result["discount"], 300)
        self.assertEqual(result["total"], result["items"] + result["shipping"] - 300)

    def test_bundle_below_threshold_pays_shipping(self):
        self.assertEqual(
            checkout([("mug", 2), ("tee", 1)]),
            {"items": 4900, "shipping": 495, "discount": 300, "total": 5095},
        )

    def test_shipping_decided_on_items_before_discount(self):
        with mock.patch.dict("shop.checkout.PRICES", {"mug": 2600}):
            result = checkout([("mug", 1), ("tee", 1)])
        self.assertEqual(
            result, {"items": 5100, "shipping": 0, "discount": 300, "total": 4800}
        )

    def test_carts_without_bundle_are_unchanged(self):
        cases = {
            "mug only": ([("mug", 2)], 2400, 495),
            "tee only": ([("tee", 3)], 7500, 0),
            "tee with zero mugs": ([("tee", 1), ("mug", 0)], 2500, 495),
            "mug with zero tees": ([("mug", 1), ("tee", 0)], 1200, 495),
            "posters": ([("poster", 2)], 2000, 495),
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


if __name__ == "__main__":
    unittest.main()
