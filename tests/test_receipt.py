import unittest

from shop.receipt import receipt


class ReceiptTest(unittest.TestCase):
    def test_member_receipt(self):
        self.assertIn("Member discount (15%): -1125", receipt([("tee", 3)], member=True))

    def test_member_receipt_without_discount(self):
        text = receipt([("mug", 1)], member=True)
        self.assertNotIn("Member discount", text)
        self.assertIn("Total: 1695", text)
