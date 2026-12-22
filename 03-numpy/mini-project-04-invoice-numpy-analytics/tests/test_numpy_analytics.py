"""Acceptance tests T01-T12 for the NumPy analytics layer.

Run from the project folder:
    python -m unittest discover -s tests -v
"""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from file_io import load_portfolio
from main import main
from models import Invoice
from numpy_analytics import (build_arrays, calculate_balances, classify_statuses,
                             overdue_mask, summarize_portfolio)

FIXTURE = Path(__file__).parent.parent / "data" / "invoices.csv"


def state_of(portfolio):
    return [(inv.invoice_id, inv.total_amount, inv.paid_amount, inv.days_overdue)
            for inv in portfolio.invoices()]


class AnalyticsBeforePaymentTests(unittest.TestCase):
    def setUp(self):
        self.portfolio = load_portfolio(FIXTURE)
        self.report = summarize_portfolio(self.portfolio.invoices())

    def test_t01_totals(self):
        self.assertEqual(self.report["invoice_count"], 6)
        self.assertEqual(self.report["total_invoiced_mkd"], 55300)
        self.assertEqual(self.report["total_paid_mkd"], 21300)
        self.assertEqual(self.report["total_outstanding_mkd"], 34000)

    def test_t02_overdue_mask(self):
        ids = [row["invoice_id"] for row in self.report["overdue_invoices"]]
        self.assertEqual(ids, ["INV-102", "INV-103", "INV-106"])
        self.assertEqual(self.report["overdue_outstanding_mkd"], 19000)
        first = self.report["overdue_invoices"][0]
        self.assertEqual(first, {"invoice_id": "INV-102", "customer": "Delta",
                                 "balance_mkd": 5000, "days_overdue": 12})

    def test_t03_status_counts(self):
        self.assertEqual(self.report["status_counts"], {"PAID": 2, "OVERDUE": 3, "UNPAID": 1})

    def test_t04_mean_and_median(self):
        self.assertAlmostEqual(self.report["average_outstanding_mkd"], 5666.67, places=2)
        self.assertEqual(self.report["median_outstanding_mkd"], 5000.0)

    def test_t05_ranking_with_tie_break(self):
        ranked = [(r["invoice_id"], r["balance_mkd"]) for r in self.report["ranked_invoices"]]
        self.assertEqual(ranked, [
            ("INV-104", 15000), ("INV-103", 9000),
            ("INV-102", 5000), ("INV-106", 5000),   # tie -> ID ascending
            ("INV-101", 0), ("INV-105", 0),         # tie -> ID ascending
        ])

    def test_t11_report_does_not_change_invoices(self):
        before = state_of(self.portfolio)
        summarize_portfolio(self.portfolio.invoices())
        build_arrays(self.portfolio.invoices())
        self.assertEqual(state_of(self.portfolio), before)

    def test_t12_arrays_aligned_and_int64(self):
        arrays = build_arrays(self.portfolio.invoices())
        shapes = {name: arr.shape for name, arr in arrays.items()}
        self.assertEqual(set(shapes.values()), {(6,)})
        for name in ("total", "paid", "days"):
            self.assertEqual(arrays[name].dtype, np.int64)
        # Each array position must belong to the same invoice.
        for i, invoice in enumerate(self.portfolio.invoices()):
            self.assertEqual(arrays["invoice_ids"][i], invoice.invoice_id)
            self.assertEqual(arrays["total"][i], invoice.total_amount)
            self.assertEqual(arrays["paid"][i], invoice.paid_amount)
            self.assertEqual(arrays["days"][i], invoice.days_overdue)


class PaymentTests(unittest.TestCase):
    def setUp(self):
        self.portfolio = load_portfolio(FIXTURE)
        self.portfolio.get_invoice("INV-102").apply_payment(5000)
        self.report = summarize_portfolio(self.portfolio.invoices())

    def test_t06_inv_102_becomes_paid(self):
        statuses = {r["invoice_id"]: r["status"] for r in self.report["ranked_invoices"]}
        self.assertEqual(statuses["INV-102"], "PAID")
        self.assertEqual(self.report["overdue_outstanding_mkd"], 14000)
        ids = [row["invoice_id"] for row in self.report["overdue_invoices"]]
        self.assertEqual(ids, ["INV-103", "INV-106"])

    def test_t07_updated_totals(self):
        self.assertEqual(self.report["total_invoiced_mkd"], 55300)
        self.assertEqual(self.report["total_paid_mkd"], 26300)
        self.assertEqual(self.report["total_outstanding_mkd"], 29000)
        self.assertEqual(self.report["status_counts"], {"PAID": 3, "OVERDUE": 2, "UNPAID": 1})


class EdgeCaseTests(unittest.TestCase):
    def test_t08_empty_portfolio(self):
        report = summarize_portfolio([])
        self.assertEqual(report["invoice_count"], 0)
        self.assertEqual(report["total_outstanding_mkd"], 0)
        self.assertEqual(report["status_counts"], {"PAID": 0, "OVERDUE": 0, "UNPAID": 0})
        self.assertIsNone(report["average_outstanding_mkd"])
        self.assertIsNone(report["median_outstanding_mkd"])
        self.assertEqual(report["ranked_invoices"], [])

    def test_t09_json_serializable_plain_types(self):
        report = summarize_portfolio(load_portfolio(FIXTURE).invoices())
        text = json.dumps(report)  # raises TypeError if a NumPy scalar slipped through
        self.assertEqual(json.loads(text), report)
        self.assertIs(type(report["total_invoiced_mkd"]), int)
        self.assertIs(type(report["average_outstanding_mkd"]), float)
        self.assertIs(type(report["ranked_invoices"][0]["balance_mkd"]), int)

    def test_t10_invalid_invoice_values_rejected(self):
        for args in [("INV-1", "A", 1000, 2000, 0),     # paid > total
                     ("INV-1", "A", 1000.5, 0, 0),      # float
                     ("INV-1", "A", 1000, 0, -3),       # negative days
                     ("INV-1", "A", "1000", 0, 0)]:     # string
            with self.subTest(args=args), self.assertRaises(ValueError):
                Invoice(*args)

    def test_vectorized_helpers(self):
        total = np.array([12000, 8000, 9000, 15000], dtype=np.int64)
        paid = np.array([12000, 3000, 0, 0], dtype=np.int64)
        days = np.array([0, 12, 5, 0], dtype=np.int64)
        balance = calculate_balances(total, paid)
        np.testing.assert_array_equal(balance, [0, 5000, 9000, 15000])
        np.testing.assert_array_equal(overdue_mask(balance, days), [False, True, True, False])
        np.testing.assert_array_equal(classify_statuses(balance, days),
                                      ["PAID", "OVERDUE", "OVERDUE", "UNPAID"])


class AppTests(unittest.TestCase):
    def test_app_writes_before_and_after_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "report.json"
            with contextlib.redirect_stdout(io.StringIO()):
                code = main(["--input", str(FIXTURE), "--output", str(output)])
            self.assertEqual(code, 0)
            report = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(report["before_payment"]["total_paid_mkd"], 21300)
        self.assertEqual(report["after_payment"]["total_paid_mkd"], 26300)
        self.assertEqual(report["payment"], {"invoice_id": "INV-102", "amount_mkd": 5000})


if __name__ == "__main__":
    unittest.main()
