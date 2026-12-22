import argparse
import os
import sys
from pathlib import Path

from file_io import load_portfolio, save_report
from numpy_analytics import summarize_portfolio

BASE_DIR = Path(__file__).parent
DEFAULT_INPUT = BASE_DIR / "data" / "invoices.csv"
DEFAULT_OUTPUT = BASE_DIR / "outputs" / "analytics_report.json"


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Invoice Portfolio NumPy Analytics v0.5")
    parser.add_argument("--input", default=DEFAULT_INPUT, help="invoice CSV file")
    parser.add_argument("--output", default=DEFAULT_OUTPUT, help="JSON report file")
    parser.add_argument("--pay-id", default="INV-102", help="invoice that receives a payment")
    parser.add_argument("--pay-amount", type=int, default=5000, help="payment in whole MKD")
    return parser.parse_args(argv)


def format_mkd(value):
    return "n/a" if value is None else f"{value:,.2f} MKD"


def print_report(title, report):
    counts = report["status_counts"]
    print(title)
    print(f"  Invoice count:        {report['invoice_count']}")
    print(f"  Total invoiced:       {report['total_invoiced_mkd']:,} MKD")
    print(f"  Total paid:           {report['total_paid_mkd']:,} MKD")
    print(f"  Total outstanding:    {report['total_outstanding_mkd']:,} MKD")
    print(f"  Overdue outstanding:  {report['overdue_outstanding_mkd']:,} MKD")
    print(f"  PAID / OVERDUE / UNPAID: {counts['PAID']} / {counts['OVERDUE']} / {counts['UNPAID']}")
    print(f"  Average outstanding:  {format_mkd(report['average_outstanding_mkd'])}")
    print(f"  Median outstanding:   {format_mkd(report['median_outstanding_mkd'])}")
    print("  Overdue invoices:")
    for row in report["overdue_invoices"]:
        print(f"    {row['invoice_id']} {row['customer']:<10} {row['balance_mkd']:>7,} MKD  "
              f"{row['days_overdue']} days")
    print("  Ranking by outstanding:")
    for row in report["ranked_invoices"]:
        print(f"    {row['rank']}. {row['invoice_id']} {row['balance_mkd']:>7,} MKD  {row['status']}")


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

    print("Invoice Portfolio NumPy Analytics v0.5\n")
    before = summarize_portfolio(portfolio.invoices())
    print_report("Before payment:", before)

    try:
        # The payment goes through the validated Invoice method, never through the arrays.
        portfolio.apply_payment(args.pay_id, args.pay_amount)
    except (KeyError, ValueError) as exc:
        print(f"Error: payment failed: {exc}", file=sys.stderr)
        print("No new report was written.", file=sys.stderr)
        return 1

    print(f"\nApplied payment of {args.pay_amount:,} MKD to {args.pay_id}\n")
    after = summarize_portfolio(portfolio.invoices())  # arrays are rebuilt from objects
    print_report("After payment:", after)

    report = {
        "before_payment": before,
        "payment": {"invoice_id": args.pay_id, "amount_mkd": args.pay_amount},
        "after_payment": after,
    }
    save_report(report, args.output)
    print(f"\nReport saved to {os.path.relpath(args.output)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
