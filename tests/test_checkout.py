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

    def test_discount_starts_at_2000_cents_of_products(self):
        at = checkout([("poster", 2)], member=True)
        self.assertEqual((at["discount"], at["total"]), (300, 2195))
        with mock.patch.dict(PRICES, {"sticker": 1999}):
            below = checkout([("sticker", 1)], member=True)
        self.assertEqual((below["discount"], below["total"]), (0, 2494))

    def test_discount_rounds_down_to_the_cent(self):
        with mock.patch.dict(PRICES, {"sticker": 2019}):
            self.assertEqual(checkout([("sticker", 1)], member=True)["discount"], 302)
