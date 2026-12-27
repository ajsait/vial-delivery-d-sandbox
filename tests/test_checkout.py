import unittest
from unittest.mock import patch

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
        r = checkout([("poster", 2)], member=True)
        self.assertEqual((r["items"], r["discount"], r["total"]), (2000, 300, 2195))

    def test_member_pays_full_price_below_2000_cents(self):
        with patch.dict(PRICES, {"badge": 1999}):
            r = checkout([("badge", 1)], member=True)
            self.assertEqual(r["discount"], 0)
            self.assertEqual(r["total"], checkout([("badge", 1)])["total"])

    def test_member_discount_rounds_down(self):
        with patch.dict(PRICES, {"badge": 2005}):
            self.assertEqual(checkout([("badge", 1)], member=True)["discount"], 300)
