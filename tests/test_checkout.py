import unittest
from unittest import mock

from shop.checkout import PRICES, checkout


class CheckoutTest(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)

    def test_mug_and_tee_get_bundle_discount(self):
        self.assertEqual(
            checkout([("mug", 1), ("tee", 1)]),
            {"items": 3700, "shipping": 495, "discount": 300, "total": 3895},
        )

    def test_bundle_discount_applies_once_per_cart(self):
        for cart in (
            [("mug", 2), ("tee", 2)],
            [("tee", 1), ("mug", 1), ("tee", 1), ("mug", 1)],
        ):
            with self.subTest(cart=cart):
                self.assertEqual(
                    checkout(cart),
                    {"items": 7400, "shipping": 0, "discount": 300, "total": 7100},
                )

    def test_cart_may_be_a_one_shot_iterable(self):
        self.assertEqual(checkout(iter([("mug", 1), ("tee", 1)]))["discount"], 300)

    def test_zero_quantity_does_not_complete_bundle(self):
        for cart in ([("mug", 1), ("tee", 0)], [("mug", 0), ("tee", 1)]):
            with self.subTest(cart=cart):
                self.assertEqual(checkout(cart)["discount"], 0)

    def test_shipping_is_decided_before_discount(self):
        # No current prices put a bundle just above the free-shipping threshold.
        with mock.patch.dict(PRICES, {"poster": 1500}):
            result = checkout([("mug", 1), ("tee", 1), ("poster", 1)])
        self.assertEqual(
            result, {"items": 5200, "shipping": 0, "discount": 300, "total": 4900}
        )

    def test_carts_without_bundle_are_unchanged(self):
        for cart, items, shipping, total in (
            ([], 0, 495, 495),
            ([("mug", 2)], 2400, 495, 2895),
            ([("tee", 2)], 5000, 495, 5495),
            ([("tee", 1), ("poster", 3)], 5500, 0, 5500),
        ):
            with self.subTest(cart=cart):
                self.assertEqual(
                    checkout(cart),
                    {"items": items, "shipping": shipping, "discount": 0, "total": total},
                )


if __name__ == "__main__":
    unittest.main()
