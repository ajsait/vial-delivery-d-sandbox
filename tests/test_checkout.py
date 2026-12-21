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
        result = checkout([("mug", 3), ("tee", 2), ("mug", 1)])
        self.assertEqual(result["discount"], 300)
        self.assertEqual(result["total"], result["items"] + result["shipping"] - 300)

    def test_no_bundle_no_discount(self):
        for cart in (
            [("mug", 2)],
            [("tee", 1), ("poster", 1)],
            [("mug", 1), ("tee", 0)],
            [("mug", 0), ("tee", 1)],
            [],
        ):
            with self.subTest(cart=cart):
                self.assertEqual(checkout(cart)["discount"], 0)

    def test_non_bundle_carts_otherwise_unchanged(self):
        self.assertEqual(
            checkout([("tee", 1), ("poster", 1)]),
            {"items": 3500, "shipping": 495, "discount": 0, "total": 3995},
        )
        self.assertEqual(
            checkout([("tee", 3)]),
            {"items": 7500, "shipping": 0, "discount": 0, "total": 7500},
        )

    def test_shipping_decided_on_pre_discount_items(self):
        prices = dict(checkout_module.PRICES, poster=1500)
        with mock.patch.dict(checkout_module.PRICES, prices):
            result = checkout([("mug", 1), ("tee", 1), ("poster", 1)])
        self.assertEqual(
            result, {"items": 5200, "shipping": 0, "discount": 300, "total": 4900}
        )

    def test_bundle_at_threshold_pays_shipping(self):
        self.assertEqual(
            checkout([("mug", 2), ("tee", 1)]),
            {"items": 4900, "shipping": 495, "discount": 300, "total": 5095},
        )

    def test_bundle_at_exactly_free_shipping_threshold_pays_shipping(self):
        prices = dict(checkout_module.PRICES, poster=1300)
        with mock.patch.dict(checkout_module.PRICES, prices):
            result = checkout([("mug", 1), ("tee", 1), ("poster", 1)])
        self.assertEqual(
            result, {"items": 5000, "shipping": 495, "discount": 300, "total": 5195}
        )

    def test_cart_may_be_a_one_shot_iterator(self):
        self.assertEqual(
            checkout(iter([("mug", 1), ("tee", 1)])),
            {"items": 3700, "shipping": 495, "discount": 300, "total": 3895},
        )

    def test_each_line_is_priced_as_it_arrives(self):
        def reused_line():
            line = ["mug", 1]
            yield line
            line[0] = "poster"
            yield line

        self.assertEqual(
            checkout(reused_line()),
            {"items": 2200, "shipping": 495, "discount": 0, "total": 2695},
        )


if __name__ == "__main__":
    unittest.main()
