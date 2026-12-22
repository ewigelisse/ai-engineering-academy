"""Unit tests for the Invoice class (no files needed)."""
import unittest

from models import Invoice


def snapshot(invoice):
    return (invoice.total_amount, invoice.paid_amount, invoice.balance, invoice.status)


class InvoiceConstructionTests(unittest.TestCase):
    def test_valid_invoice_exposes_values(self):
        invoice = Invoice(" INV-102 ", " Delta ", 8000, 3000, 12)
        self.assertEqual(invoice.invoice_id, "INV-102")
        self.assertEqual(invoice.customer, "Delta")
        self.assertEqual(invoice.balance, 5000)
        self.assertEqual(invoice.status, "OVERDUE")

    def test_t06_paid_greater_than_total_rejected(self):
        with self.assertRaises(ValueError):
            Invoice("INV-1", "Atlas", 1000, 2000, 0)

    def test_t07_negative_overdue_days_rejected(self):
        with self.assertRaises(ValueError):
            Invoice("INV-1", "Atlas", 1000, 0, -1)

    def test_wrong_types_rejected(self):
        for bad in (10.5, "1000", True, None):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                Invoice("INV-1", "Atlas", bad, 0, 0)

    def test_empty_text_rejected(self):
        with self.assertRaises(ValueError):
            Invoice("  ", "Atlas", 1000, 0, 0)
        with self.assertRaises(ValueError):
            Invoice("INV-1", "", 1000, 0, 0)

    def test_amounts_are_read_only(self):
        invoice = Invoice("INV-1", "Atlas", 1000, 0, 0)
        with self.assertRaises(AttributeError):
            invoice.balance = 0
        with self.assertRaises(AttributeError):
            invoice.status = "PAID"
        with self.assertRaises(AttributeError):
            invoice.paid_amount = 1000


class InvoiceStatusTests(unittest.TestCase):
    def test_t10_fully_paid_with_overdue_days_is_paid(self):
        self.assertEqual(Invoice("INV-1", "A", 4500, 4500, 7).status, "PAID")

    def test_partial_not_overdue_is_unpaid(self):
        self.assertEqual(Invoice("INV-1", "A", 15000, 0, 0).status, "UNPAID")

    def test_partial_overdue_is_overdue(self):
        self.assertEqual(Invoice("INV-1", "A", 9000, 0, 5).status, "OVERDUE")


class InvoicePaymentTests(unittest.TestCase):
    def test_t02_payment_settles_invoice(self):
        invoice = Invoice("INV-102", "Delta", 8000, 3000, 12)
        invoice.apply_payment(5000)
        self.assertEqual(invoice.balance, 0)
        self.assertEqual(invoice.paid_amount, 8000)
        self.assertEqual(invoice.status, "PAID")

    def test_partial_payment_reduces_balance(self):
        invoice = Invoice("INV-102", "Delta", 8000, 3000, 12)
        invoice.apply_payment(2000)
        self.assertEqual(invoice.balance, 3000)
        self.assertEqual(invoice.status, "OVERDUE")

    def test_t03_payment_on_fully_paid_invoice_rejected(self):
        invoice = Invoice("INV-101", "Northwind", 12000, 12000, 0)
        before = snapshot(invoice)
        with self.assertRaises(ValueError):
            invoice.apply_payment(1)
        self.assertEqual(snapshot(invoice), before)

    def test_overpayment_rejected(self):
        invoice = Invoice("INV-102", "Delta", 8000, 3000, 12)
        before = snapshot(invoice)
        with self.assertRaises(ValueError):
            invoice.apply_payment(6000)
        self.assertEqual(snapshot(invoice), before)

    def test_t04_zero_or_negative_payment_rejected(self):
        invoice = Invoice("INV-102", "Delta", 8000, 3000, 12)
        before = snapshot(invoice)
        for bad in (0, -100):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                invoice.apply_payment(bad)
        self.assertEqual(snapshot(invoice), before)

    def test_t05_float_string_bool_payment_rejected(self):
        invoice = Invoice("INV-102", "Delta", 8000, 3000, 12)
        before = snapshot(invoice)
        for bad in (100.0, "100", True):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                invoice.apply_payment(bad)
        self.assertEqual(snapshot(invoice), before)


if __name__ == "__main__":
    unittest.main()
