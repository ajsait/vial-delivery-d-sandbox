import unittest

from shop.receipt import receipt


class ReceiptTest(unittest.TestCase):
    def test_member_receipt(self):
        self.assertIn("Member discount (15%): -1125", receipt([("tee", 3)], member=True))

    def test_member_receipt_without_discount_has_no_discount_line(self):
        self.assertEqual(receipt([("mug", 1)], member=True), "Items: 1200\nShipping: 495\nTotal: 1695")
