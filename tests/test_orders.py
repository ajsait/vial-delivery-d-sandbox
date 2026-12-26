import json
import os
import tempfile
import unittest

from shop.checkout import checkout
from shop.orders import save_order


class SaveOrderTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "orders.jsonl")

    def read(self):
        with open(self.path, encoding="utf-8") as f:
            return f.read()

    def test_writes_order_as_one_line(self):
        order = checkout([("mug", 1)])
        save_order(order, self.path)
        text = self.read()
        self.assertTrue(text.endswith("\n"))
        self.assertEqual(text.count("\n"), 1)
        self.assertEqual(json.loads(text), order)

    def test_appends_after_existing_orders(self):
        first = checkout([("mug", 1)])
        second = checkout([("tee", 3)])
        save_order(first, self.path)
        save_order(second, self.path)
        text = self.read()
        self.assertTrue(text.endswith("\n"))
        lines = text.splitlines()
        self.assertEqual([json.loads(line) for line in lines], [first, second])


if __name__ == "__main__":
    unittest.main()
