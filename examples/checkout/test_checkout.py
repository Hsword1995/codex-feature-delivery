import unittest

from checkout import checkout


class CheckoutTests(unittest.TestCase):
    def test_confirmation_itemizes_fee_once(self):
        confirmation, _ = checkout(10000, 300)
        fees = [row for row in confirmation if row[0] == "手续费"]
        self.assertEqual(fees, [("手续费", "3.00 元")])

    def test_confirmation_total(self):
        confirmation, _ = checkout(10000, 300)
        self.assertEqual(confirmation[-1], ("总计", "103.00 元"))

    def test_payment_with_fee(self):
        _, request = checkout(10000, 300)
        self.assertEqual(request["amount_cents"], 10300)

    def test_payment_without_fee(self):
        _, request = checkout(10000, 0)
        self.assertEqual(request["amount_cents"], 10000)
