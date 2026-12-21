import argparse
import os
import sys
from pathlib import Path

from file_io import load_portfolio, save_report

BASE_DIR = Path(__file__).parent
DEFAULT_INPUT = BASE_DIR / "data" / "invoices.csv"
DEFAULT_OUTPUT = BASE_DIR / "outputs" / "summary.json"


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Invoice Portfolio Analyzer v0.4")
    parser.add_argument("--input", default=DEFAULT_INPUT, help="invoice CSV file")
    parser.add_argument("--output", default=DEFAULT_OUTPUT, help="JSON report file")
    parser.add_argument("--pay-id", default="INV-102", help="invoice that receives a payment")
    parser.add_argument("--pay-amount", type=int, default=5000, help="payment in whole MKD")
    return parser.parse_args(argv)


def print_summary(title, summary):
    counts = summary["status_counts"]
    print(title)
    print(f"  Invoice count:       {summary['invoice_count']}")
    print(f"  Total invoiced:      {summary['total_invoiced_mkd']:,} MKD")
    print(f"  Total paid:          {summary['total_paid_mkd']:,} MKD")
    print(f"  Total outstanding:   {summary['total_outstanding_mkd']:,} MKD")
    print(f"  Overdue outstanding: {summary['overdue_outstanding_mkd']:,} MKD")
    print(f"  PAID / OVERDUE / UNPAID: {counts['PAID']} / {counts['OVERDUE']} / {counts['UNPAID']}")


def print_invoice(invoice):
    print(f"  {invoice.invoice_id} ({invoice.customer}): balance {invoice.balance:,} MKD, "
          f"status {invoice.status}")


def main(argv=None):
    args = parse_args(argv)
    try:
        portfolio = load_portfolio(args.input)
    except FileNotFoundError:
        print(f"Error: input file not found: {args.input}", file=sys.stderr)
        print("No new report was written.", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"Error: invalid input file: {exc}", file=sys.stderr)
        print("No new report was written.", file=sys.stderr)
        return 1

    print("Invoice Portfolio Analyzer v0.4")
    print_summary("Before payment:", portfolio.summary())

    try:
        invoice = portfolio.get_invoice(args.pay_id)
        print(f"\nLookup {args.pay_id}:")
        print_invoice(invoice)
        portfolio.apply_payment(args.pay_id, args.pay_amount)
    except (KeyError, ValueError) as exc:
        print(f"Error: payment failed: {exc}", file=sys.stderr)
        print("No new report was written.", file=sys.stderr)
        return 1

    print(f"Applied payment of {args.pay_amount:,} MKD:")
    print_invoice(invoice)
    print()
    summary = portfolio.summary()
    print_summary("After payment:", summary)

    save_report(summary, args.output)
    print(f"\nReport saved to {os.path.relpath(args.output)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
