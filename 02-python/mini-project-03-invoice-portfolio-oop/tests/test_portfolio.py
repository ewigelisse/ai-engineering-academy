"""Tests for InvoicePortfolio, the CSV loader and the full application."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from file_io import load_portfolio
from main import main
from models import Invoice
from portfolio import InvoicePortfolio

HEADER = "invoice_id,customer,total_amount,paid_amount,days_overdue\n"
FIXTURE = Path(__file__).parent.parent / "data" / "invoices.csv"


class PortfolioTests(unittest.TestCase):
    def setUp(self):
        self.portfolio = load_portfolio(FIXTURE)

    def test_t01_fixture_matches_v03(self):
        self.assertEqual(self.portfolio.summary(), {
            "invoice_count": 6,
            "total_invoiced_mkd": 55300,
            "total_paid_mkd": 21300,
            "total_outstanding_mkd": 34000,
            "overdue_outstanding_mkd": 19000,
            "status_counts": {"PAID": 2, "OVERDUE": 3, "UNPAID": 1},
        })

    def test_t02_payment_updates_totals(self):
        self.portfolio.get_invoice("INV-102").apply_payment(5000)
        summary = self.portfolio.summary()
        self.assertEqual(self.portfolio.get_invoice("INV-102").balance, 0)
        self.assertEqual(self.portfolio.get_invoice("INV-102").status, "PAID")
        self.assertEqual(summary["total_invoiced_mkd"], 55300)
        self.assertEqual(summary["total_paid_mkd"], 26300)
        self.assertEqual(summary["total_outstanding_mkd"], 29000)
        self.assertEqual(summary["overdue_outstanding_mkd"], 14000)
        self.assertEqual(summary["status_counts"], {"PAID": 3, "OVERDUE": 2, "UNPAID": 1})

    def test_failed_second_payment_changes_no_totals(self):
        self.portfolio.apply_payment("INV-102", 5000)
        before = self.portfolio.summary()
        with self.assertRaises(ValueError):
            self.portfolio.apply_payment("INV-102", 1)
        self.assertEqual(self.portfolio.summary(), before)

    def test_paid_plus_outstanding_equals_invoiced(self):
        for step in (None, ("INV-103", 4000), ("INV-104", 15000)):
            if step:
                self.portfolio.apply_payment(*step)
            self.assertEqual(self.portfolio.total_paid + self.portfolio.total_outstanding,
                             self.portfolio.total_invoiced)

    def test_t08_duplicate_id_rejected_count_unchanged(self):
        with self.assertRaises(ValueError):
            self.portfolio.add_invoice(Invoice("INV-101", "Copy", 1, 0, 0))
        self.assertEqual(self.portfolio.count(), 6)

    def test_t09_unknown_id_raises_key_error(self):
        with self.assertRaises(KeyError):
            self.portfolio.get_invoice("INV-999")
        with self.assertRaises(KeyError):
            self.portfolio.apply_payment("INV-999", 100)

    def test_invoices_returns_a_copy(self):
        listed = self.portfolio.invoices()
        listed.clear()
        self.assertEqual(self.portfolio.count(), 6)

    def test_empty_portfolio_has_zero_totals(self):
        summary = InvoicePortfolio().summary()
        self.assertEqual(summary["invoice_count"], 0)
        self.assertEqual(summary["total_outstanding_mkd"], 0)
        self.assertEqual(summary["status_counts"], {"PAID": 0, "OVERDUE": 0, "UNPAID": 0})


class LoaderAndAppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.tmp_dir = Path(self.tmp.name)
        self.output = self.tmp_dir / "outputs" / "summary.json"

    def tearDown(self):
        self.tmp.cleanup()

    def write_csv(self, text):
        path = self.tmp_dir / "invoices.csv"
        path.write_text(text, encoding="utf-8")
        return path

    def run_app(self, *extra):
        err = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            code = main(["--output", str(self.output), *extra])
        return code, err.getvalue()

    def test_t11_empty_valid_csv(self):
        portfolio = load_portfolio(self.write_csv(HEADER))
        self.assertEqual(portfolio.count(), 0)
        self.assertEqual(portfolio.summary(), InvoicePortfolio().summary())

    def test_invalid_row_has_row_context(self):
        path = self.write_csv(HEADER + "INV-1,Atlas,1000,0,0\nINV-2,Delta,12.5,0,0\n")
        with self.assertRaises(ValueError) as ctx:
            load_portfolio(path)
        self.assertIn("INV-2", str(ctx.exception))
        self.assertIn("row 3", str(ctx.exception))

    def test_duplicate_row_in_csv_rejected(self):
        path = self.write_csv(HEADER + "INV-1,Atlas,1000,0,0\nINV-1,Delta,500,0,0\n")
        with self.assertRaises(ValueError) as ctx:
            load_portfolio(path)
        self.assertIn("Duplicate invoice_id INV-1", str(ctx.exception))

    def test_missing_file_gives_exit_code_1(self):
        code, err = self.run_app("--input", str(self.tmp_dir / "missing.csv"))
        self.assertEqual(code, 1)
        self.assertIn("input file not found", err)
        self.assertFalse(self.output.exists())

    def test_t12_report_after_payment(self):
        code, _ = self.run_app("--input", str(FIXTURE))
        self.assertEqual(code, 0)
        report = json.loads(self.output.read_text(encoding="utf-8"))
        self.assertEqual(report, {
            "invoice_count": 6,
            "total_invoiced_mkd": 55300,
            "total_paid_mkd": 26300,
            "total_outstanding_mkd": 29000,
            "overdue_outstanding_mkd": 14000,
            "status_counts": {"PAID": 3, "OVERDUE": 2, "UNPAID": 1},
        })

    def test_failed_payment_writes_no_report(self):
        code, err = self.run_app("--input", str(FIXTURE), "--pay-id", "INV-101", "--pay-amount", "1")
        self.assertEqual(code, 1)
        self.assertIn("payment failed", err)
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
