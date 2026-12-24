"""Acceptance tests T01-T16 and edge cases for the Pandas pipeline.

Run from the project folder:
    python -m unittest discover -s tests -v
"""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from main import main
from pandas_pipeline import (REQUIRED_COLUMNS, add_derived_columns, load_and_validate, load_raw,
                             summarize_by_customer, summarize_by_status, summarize_invoices,
                             summarize_quality, validate)

DATA = Path(__file__).parent.parent / "data"
RAW, CLEAN = DATA / "invoices_raw.csv", DATA / "invoices_clean.csv"
HEADER = ",".join(REQUIRED_COLUMNS) + "\n"


class TempDirTestCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def write_csv(self, text):
        path = self.tmp / "input.csv"
        path.write_text(text, encoding="utf-8")
        return path

    def run_app(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main([*args, "--output-dir", str(self.tmp / "reports")])
        return code, err.getvalue()


class CleaningTests(unittest.TestCase):
    def setUp(self):
        self.validated, self.rejected = load_and_validate(RAW)

    def assert_rejected(self, invoice_id, source_row, reason):
        row = self.rejected.loc[self.rejected["invoice_id"].eq(invoice_id)]
        self.assertEqual(row[["source_row", "reason"]].values.tolist(), [[source_row, reason]])

    def test_t01_raw_csv_has_ten_rows(self):
        raw = load_raw(RAW)
        self.assertEqual(len(raw), 10)
        self.assertEqual(raw.columns.tolist(), ["source_row", *REQUIRED_COLUMNS])

    def test_t02_customer_is_trimmed(self):
        row = self.validated.loc[self.validated["invoice_id"].eq("INV-102")]
        self.assertEqual(row["customer"].tolist(), ["Delta"])

    def test_t03_second_inv_103_rejected(self):
        self.assert_rejected("INV-103", 8, "duplicate invoice_id")
        kept = self.validated.loc[self.validated["invoice_id"].eq("INV-103"), "source_row"]
        self.assertEqual(kept.tolist(), [4])

    def test_t04_missing_total_rejected(self):
        self.assert_rejected("INV-107", 9, "missing total_mkd")

    def test_t05_overpayment_rejected(self):
        self.assert_rejected("INV-108", 10, "paid_mkd exceeds total_mkd")

    def test_t06_invalid_number_rejected(self):
        self.assert_rejected("INV-109", 11, "invalid total_mkd")

    def test_t07_quality_counts(self):
        self.assertEqual(summarize_quality(self.validated, self.rejected), {
            "raw_rows": 10, "valid_rows": 6, "rejected_rows": 4,
            "rejection_reasons": {"duplicate invoice_id": 1, "invalid total_mkd": 1,
                                  "missing total_mkd": 1, "paid_mkd exceeds total_mkd": 1},
        })

    def test_result_equals_clean_file(self):
        expected, rejected = load_and_validate(CLEAN)
        self.assertTrue(rejected.empty)
        pd.testing.assert_frame_equal(self.validated, expected)


class MetricsTests(unittest.TestCase):
    def setUp(self):
        self.validated, _ = load_and_validate(RAW)
        self.summary = summarize_invoices(self.validated)

    def test_t08_totals(self):
        self.assertEqual(self.summary["total_invoiced_mkd"], 55300)
        self.assertEqual(self.summary["total_paid_mkd"], 21300)

    def test_t09_outstanding_and_overdue(self):
        self.assertEqual(self.summary["total_outstanding_mkd"], 34000)
        self.assertEqual(self.summary["overdue_outstanding_mkd"], 19000)

    def test_t10_status_counts(self):
        self.assertEqual(self.summary["status_counts"], {"PAID": 2, "OVERDUE": 3, "UNPAID": 1})

    def test_t11_mean_and_median(self):
        self.assertEqual(self.summary["average_outstanding_mkd"], 5666.67)
        self.assertEqual(self.summary["median_outstanding_mkd"], 5000.0)

    def test_t12_top_outstanding_with_tie_by_id(self):
        top = [(r["invoice_id"], r["outstanding_mkd"]) for r in self.summary["top_outstanding"]]
        self.assertEqual(top, [("INV-104", 15000), ("INV-103", 9000), ("INV-102", 5000)])

    def test_t13_overdue_ids(self):
        self.assertEqual(self.summary["overdue_invoice_ids"], ["INV-102", "INV-103", "INV-106"])

    def test_paid_invoice_with_overdue_days_is_paid(self):
        df = add_derived_columns(self.validated)
        self.assertEqual(df.loc[df["invoice_id"].eq("INV-105"), "status"].tolist(), ["PAID"])


class EdgeCaseTests(TempDirTestCase):
    def reasons_for(self, *rows):
        _, rejected = load_and_validate(self.write_csv(HEADER + "\n".join(rows) + "\n"))
        return dict(zip(rejected["source_row"], rejected["reason"]))

    def test_t14_missing_column(self):
        path = self.write_csv("invoice_id,customer,total_mkd,paid_mkd\nINV-1,A,10,0\n")
        with self.assertRaisesRegex(ValueError, "Missing required columns: overdue_days"):
            load_and_validate(path)
        code, err = self.run_app("--input", str(path))
        self.assertEqual(code, 1)
        self.assertIn("overdue_days", err)
        self.assertFalse((self.tmp / "reports").exists())

    def test_t15_header_only(self):
        validated, rejected = load_and_validate(self.write_csv(HEADER))
        summary = summarize_invoices(validated)
        self.assertEqual(summary["invoice_count"], 0)
        self.assertEqual(summary["total_invoiced_mkd"], 0)
        self.assertEqual(summary["status_counts"], {"PAID": 0, "OVERDUE": 0, "UNPAID": 0})
        self.assertIsNone(summary["average_outstanding_mkd"])
        self.assertIsNone(summary["median_outstanding_mkd"])
        self.assertEqual(summarize_quality(validated, rejected)["raw_rows"], 0)

    def test_other_bad_values(self):
        self.assertEqual(self.reasons_for(
            " ,A,10,0,0", "INV-1,,10,0,0", "INV-2,A,10.5,0,0", "INV-3,A,-10,-20,0",
            "INV-4,A,10,0,-1", "INV-5,A,inf,0,0", "INV-6,A,10,,x",
        ), {
            2: "missing invoice_id", 3: "missing customer", 4: "non-integer total_mkd",
            5: "negative total_mkd; negative paid_mkd", 6: "negative overdue_days",
            7: "non-integer total_mkd", 8: "missing paid_mkd; invalid overdue_days",
        })

    def test_duplicate_found_after_trimming(self):
        self.assertEqual(self.reasons_for("INV-1,A,10,0,0", " INV-1 ,A,10,0,0"),
                         {3: "duplicate invoice_id"})

    def test_first_valid_row_is_kept_when_an_earlier_one_is_bad(self):
        self.assertEqual(self.reasons_for("INV-1,A,,0,0", "INV-1,A,10,0,0"),
                         {2: "missing total_mkd"})

    def test_blank_line_does_not_shift_line_numbers(self):
        self.assertEqual(self.reasons_for("INV-1,A,10,0,0", "", "INV-2,A,,0,0"),
                         {4: "missing total_mkd"})

    def test_ids_with_leading_zeros_and_na_text_are_kept(self):
        validated, _ = load_and_validate(self.write_csv(HEADER + "007,NA,10,0,0\n"))
        self.assertEqual(validated[["invoice_id", "customer"]].values.tolist(), [["007", "NA"]])

    def test_validate_does_not_change_the_raw_table(self):
        raw = load_raw(RAW)
        before = raw.copy()
        validate(raw)
        pd.testing.assert_frame_equal(raw, before)


class ExportTests(TempDirTestCase):
    def test_t16_export_and_reload(self):
        source_before = RAW.read_bytes()
        code, _ = self.run_app()
        self.assertEqual(code, 0)
        reports = self.tmp / "reports"
        validated = pd.read_csv(reports / "validated_invoices.csv")
        rejected = pd.read_csv(reports / "rejected_rows.csv")
        summary = json.loads((reports / "portfolio_summary.json").read_text(encoding="utf-8"))
        self.assertEqual(len(validated), summary["data_quality"]["valid_rows"])
        self.assertEqual(len(rejected), summary["data_quality"]["rejected_rows"])
        self.assertEqual(int(validated["outstanding_mkd"].sum()),
                         summary["portfolio"]["total_outstanding_mkd"])
        self.assertEqual(RAW.read_bytes(), source_before)

    def test_clean_file_runs_without_rejections(self):
        code, _ = self.run_app("--input", str(CLEAN))
        self.assertEqual(code, 0)
        self.assertTrue(pd.read_csv(self.tmp / "reports" / "rejected_rows.csv").empty)

    def test_missing_file(self):
        code, err = self.run_app("--input", str(self.tmp / "nope.csv"))
        self.assertEqual(code, 1)
        self.assertIn("input file not found", err)


@unittest.skip("R10 is not implemented yet")
class GroupingTests(unittest.TestCase):
    def setUp(self):
        self.validated, _ = load_and_validate(RAW)

    def test_by_status(self):
        result = summarize_by_status(self.validated)
        self.assertEqual(result[["status", "invoice_count", "outstanding_mkd"]].values.tolist(),
                         [["OVERDUE", 3, 19000], ["UNPAID", 1, 15000], ["PAID", 2, 0]])

    def test_by_customer(self):
        result = summarize_by_customer(self.validated)
        self.assertEqual(result["customer"].tolist(),
                         ["Novus", "Atlas", "Delta", "Helios", "Northwind", "Orion"])


if __name__ == "__main__":
    unittest.main()
