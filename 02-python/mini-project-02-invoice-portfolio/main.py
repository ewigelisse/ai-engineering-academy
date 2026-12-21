import argparse
import os
import sys
from pathlib import Path

from file_io import load_invoices, save_report
from invoice_rules import calculate_balance, classify_invoice, summarize_invoices

BASE_DIR = Path(__file__).parent
DEFAULT_INPUT = BASE_DIR / "data" / "invoices.csv"
DEFAULT_OUTPUT = BASE_DIR / "outputs" / "summary.json"


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Invoice Portfolio Analyzer v0.3")
    parser.add_argument("--input", default=DEFAULT_INPUT, help="Path to the invoice CSV file")
    parser.add_argument("--output", default=DEFAULT_OUTPUT, help="Path to the JSON report")
    return parser.parse_args(argv)


def print_report(invoices, summary):
    print("Invoice Portfolio Analyzer v0.3")
    print("-" * 40)
    for invoice in invoices:
        print(f"{invoice['invoice_id']} ({invoice['customer']}): "
              f"{classify_invoice(invoice)}, balance {calculate_balance(invoice):,} MKD")
    print("-" * 40)
    print(f"Invoice count:       {summary['invoice_count']}")
    print(f"Total invoiced:      {summary['total_invoiced_mkd']:,} MKD")
    print(f"Total paid:          {summary['total_paid_mkd']:,} MKD")
    print(f"Total outstanding:   {summary['total_outstanding_mkd']:,} MKD")
    print(f"Overdue outstanding: {summary['overdue_outstanding_mkd']:,} MKD")
    counts = summary["status_counts"]
    print(f"Status counts:       PAID {counts['PAID']}, OVERDUE {counts['OVERDUE']}, UNPAID {counts['UNPAID']}")


def main(argv=None):
    args = parse_args(argv)
    try:
        invoices = load_invoices(args.input)
    except FileNotFoundError:
        print(f"Error: input file not found: {args.input}", file=sys.stderr)
        print("No new report was written; any existing summary.json is out of date.", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"Error: invalid input file: {exc}", file=sys.stderr)
        print("No new report was written; any existing summary.json is out of date.", file=sys.stderr)
        return 1

    summary = summarize_invoices(invoices)
    print_report(invoices, summary)
    save_report(summary, args.output)
    print(f"Report saved to {os.path.relpath(args.output)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
