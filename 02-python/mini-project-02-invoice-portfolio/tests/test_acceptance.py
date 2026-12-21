"""Acceptance tests T01-T09 for Invoice Portfolio Analyzer v0.3.

Run from the project folder:
    python3 -m unittest discover -s tests -v
"""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from invoice_rules import classify_invoice, summarize_invoices
from file_io import load_invoices
from main import main

HEADER = "invoice_id,customer,total_amount,paid_amount,days_overdue\n"
FIXTURE = Path(__file__).parent.parent / "data" / "invoices.csv"


def make_invoice(total, paid, days):
    return {"invoice_id": "INV-T", "customer": "Test", "total_amount": total,
            "paid_amount": paid, "days_overdue": days}


class AcceptanceTests(unittest.TestCase):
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

    def run_app(self, input_path):
        """Run main() quietly and return (exit_code, stderr_text)."""
        err = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            code = main(["--input", str(input_path), "--output", str(self.output)])
        return code, err.getvalue()

    def test_t01_fixture_metrics(self):
        code, _ = self.run_app(FIXTURE)
        self.assertEqual(code, 0)
        report = json.loads(self.output.read_text(encoding="utf-8"))
        self.assertEqual(report, {
            "invoice_count": 6,
            "total_invoiced_mkd": 55300,
            "total_paid_mkd": 21300,
            "total_outstanding_mkd": 34000,
            "overdue_outstanding_mkd": 19000,
            "status_counts": {"PAID": 2, "OVERDUE": 3, "UNPAID": 1},
        })

    def test_t02_fully_paid_with_overdue_days_is_paid(self):
        self.assertEqual(classify_invoice(make_invoice(5000, 5000, 7)), "PAID")

    def test_t03_partial_payment_not_overdue_is_unpaid(self):
        self.assertEqual(classify_invoice(make_invoice(5000, 1000, 0)), "UNPAID")

    def test_t04_partial_payment_overdue_is_overdue(self):
        self.assertEqual(classify_invoice(make_invoice(5000, 1000, 2)), "OVERDUE")

    def test_t05_paid_greater_than_total_rejected(self):
        path = self.write_csv(HEADER + "INV-1,Atlas,1000,2000,0\n")
        code, err = self.run_app(path)
        self.assertEqual(code, 1)
        self.assertIn("paid_amount cannot exceed total_amount", err)
        self.assertFalse(self.output.exists())

    def test_t06_malformed_number_has_row_context(self):
        path = self.write_csv(HEADER + "INV-1,Atlas,1000,0,0\nINV-2,Delta,12.5,0,0\n")
        code, err = self.run_app(path)
        self.assertEqual(code, 1)
        self.assertIn("INV-2", err)
        self.assertIn("row 3", err)
        self.assertFalse(self.output.exists())

    def test_t07_missing_file(self):
        code, err = self.run_app(self.tmp_dir / "does_not_exist.csv")
        self.assertEqual(code, 1)
        self.assertIn("input file not found", err)
        self.assertFalse(self.output.exists())

    def test_t08a_duplicate_id_rejected(self):
        path = self.write_csv(HEADER + "INV-1,Atlas,1000,0,0\nINV-1,Delta,500,0,0\n")
        code, err = self.run_app(path)
        self.assertEqual(code, 1)
        self.assertIn("Duplicate invoice_id INV-1", err)

    def test_t08b_missing_header_rejected(self):
        path = self.write_csv("invoice_id,customer,total_amount,paid_amount\nINV-1,Atlas,1000,0\n")
        code, err = self.run_app(path)
        self.assertEqual(code, 1)
        self.assertIn("Invalid header", err)

    def test_t09_header_only_gives_zero_report(self):
        path = self.write_csv(HEADER)
        self.assertEqual(load_invoices(path), [])
        code, _ = self.run_app(path)
        self.assertEqual(code, 0)
        report = json.loads(self.output.read_text(encoding="utf-8"))
        self.assertEqual(report, summarize_invoices([]))
        self.assertEqual(report["invoice_count"], 0)
        self.assertEqual(report["total_outstanding_mkd"], 0)
        self.assertEqual(report["status_counts"], {"PAID": 0, "OVERDUE": 0, "UNPAID": 0})


if __name__ == "__main__":
    unittest.main()
