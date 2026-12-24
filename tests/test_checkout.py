import unittest
from unittest import mock

from shop.checkout import PRICES, checkout


class CheckoutTest(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)


if __name__ == "__main__":
    unittest.main()


class MemberTest(unittest.TestCase):
    def test_member_discount(self):
        self.assertEqual(checkout([("tee", 3)], member=True)["discount"], 1125)
        self.assertEqual(checkout([("tee", 3)], member=True)["total"], 6375)
        self.assertEqual(checkout([("tee", 3)])["discount"], 0)

    def test_member_discount_starts_at_2000_cents(self):
        at_threshold = checkout([("poster", 2)], member=True)
        self.assertEqual(at_threshold["discount"], 300)
        self.assertEqual(at_threshold["total"], 2000 + 495 - 300)
        below = checkout([("mug", 1)], member=True)
        self.assertEqual(below["discount"], 0)
        self.assertEqual(below["total"], checkout([("mug", 1)])["total"])

    def test_member_discount_just_below_threshold_rounds_down_above(self):
        with mock.patch.dict(PRICES, {"odd": 1999, "odd2": 2001}):
            self.assertEqual(checkout([("odd", 1)], member=True)["discount"], 0)
            above = checkout([("odd2", 1)], member=True)
            self.assertEqual(above["discount"], 300)
            self.assertEqual(above["total"], 2001 + 495 - 300)
