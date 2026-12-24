import unittest
from unittest import mock

from shop.checkout import checkout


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

    def test_member_discount_threshold(self):
        self.assertEqual(checkout([("poster", 2)], member=True)["discount"], 300)
        self.assertEqual(checkout([("poster", 2)], member=True)["total"], 2195)
        self.assertEqual(checkout([("mug", 1)], member=True)["discount"], 0)
        self.assertEqual(checkout([("mug", 1)], member=True)["total"], checkout([("mug", 1)])["total"])
        with mock.patch.dict("shop.checkout.PRICES", {"pin": 1999}):
            self.assertEqual(checkout([("pin", 1)], member=True)["discount"], 0)

    def test_member_discount_rounds_down(self):
        with mock.patch.dict("shop.checkout.PRICES", {"pin": 2010}):
            self.assertEqual(checkout([("pin", 1)], member=True)["discount"], 301)
