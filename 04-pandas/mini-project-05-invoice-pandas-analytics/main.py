import argparse
import json
import sys
from pathlib import Path

from pandas_pipeline import (add_derived_columns, load_and_validate, summarize_invoices,
                             summarize_quality)

BASE_DIR = Path(__file__).parent


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Invoice Portfolio Pandas Analytics v0.6")
    parser.add_argument("--input", type=Path, default=BASE_DIR / "data" / "invoices_raw.csv",
                        help="raw invoice CSV file")
    parser.add_argument("--output-dir", type=Path, default=BASE_DIR / "reports",
                        help="folder for the report files")
    return parser.parse_args(argv)


def save_reports(validated, rejected, summary, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    add_derived_columns(validated).to_csv(output_dir / "validated_invoices.csv", index=False)
    rejected.to_csv(output_dir / "rejected_rows.csv", index=False)
    text = json.dumps(summary, indent=2, ensure_ascii=False)
    (output_dir / "portfolio_summary.json").write_text(text + "\n", encoding="utf-8")


def format_mkd(value):
    return "n/a" if value is None else f"{value:,.2f} MKD"


def print_report(summary, rejected):
    quality, metrics = summary["data_quality"], summary["portfolio"]
    counts = metrics["status_counts"]
    print("Invoice Portfolio Pandas Analytics v0.6\n")
    print(f"Raw rows: {quality['raw_rows']}, valid: {quality['valid_rows']}, "
          f"rejected: {quality['rejected_rows']}")
    for row in rejected.itertuples():
        print(f"  line {row.source_row}: {row.invoice_id.strip() or '(no ID)'}, {row.reason}")
    print(f"\nTotal invoiced:      {metrics['total_invoiced_mkd']:,} MKD")
    print(f"Total paid:          {metrics['total_paid_mkd']:,} MKD")
    print(f"Total outstanding:   {metrics['total_outstanding_mkd']:,} MKD")
    print(f"Overdue outstanding: {metrics['overdue_outstanding_mkd']:,} MKD")
    print(f"Average outstanding: {format_mkd(metrics['average_outstanding_mkd'])}")
    print(f"Median outstanding:  {format_mkd(metrics['median_outstanding_mkd'])}")
    print(f"PAID / OVERDUE / UNPAID: {counts['PAID']} / {counts['OVERDUE']} / {counts['UNPAID']}")
    print(f"Overdue invoices: {', '.join(metrics['overdue_invoice_ids']) or 'none'}")
    print("Highest balances:")
    for row in metrics["top_outstanding"]:
        print(f"  {row['invoice_id']} {row['customer']}: {row['outstanding_mkd']:,} MKD")


def main(argv=None):
    args = parse_args(argv)
    try:
        validated, rejected = load_and_validate(args.input)
    except FileNotFoundError:
        print(f"Error: input file not found: {args.input}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"Error: invalid input file: {exc}", file=sys.stderr)
        return 1

    summary = {
        "source_file": args.input.name,
        "data_quality": summarize_quality(validated, rejected),
        "portfolio": summarize_invoices(validated),
    }
    save_reports(validated, rejected, summary, args.output_dir)
    print_report(summary, rejected)
    print(f"\nReports saved to {args.output_dir.name}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
