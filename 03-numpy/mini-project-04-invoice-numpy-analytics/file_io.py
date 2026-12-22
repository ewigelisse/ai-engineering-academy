"""CSV import and JSON export. No business rules live here."""

import csv
import json
from pathlib import Path

from models import Invoice
from portfolio import InvoicePortfolio

REQUIRED_FIELDS = ["invoice_id", "customer", "total_amount", "paid_amount", "days_overdue"]
NUMBER_FIELDS = ["total_amount", "paid_amount", "days_overdue"]


def parse_whole_number(value, field_name):
    """Turn a CSV string into an int; '12.5', 'abc' and empty cells are rejected."""
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid {field_name}: {value!r}") from exc


def row_to_invoice(row):
    numbers = {field: parse_whole_number(row[field], field) for field in NUMBER_FIELDS}
    return Invoice(
        invoice_id=row["invoice_id"] or "",
        customer=row["customer"] or "",
        **numbers,
    )


def load_portfolio(file_path):
    """Read a CSV file and return a validated InvoicePortfolio.

    Raises FileNotFoundError for a missing file and ValueError (with row number and
    invoice ID) for an invalid header or row. Nothing is returned if any row is invalid.
    """
    portfolio = InvoicePortfolio()
    with Path(file_path).open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != REQUIRED_FIELDS:
            raise ValueError(f"Invalid header: expected {REQUIRED_FIELDS}, got {reader.fieldnames}")
        for row_number, row in enumerate(reader, start=2):
            invoice_id = (row.get("invoice_id") or "").strip() or "Unknown"
            try:
                portfolio.add_invoice(row_to_invoice(row))
            except ValueError as exc:
                raise ValueError(f"Invoice {invoice_id} (row {row_number}): {exc}") from exc
    return portfolio


def save_report(report, file_path):
    output_path = Path(file_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as target:
        json.dump(report, target, indent=2, ensure_ascii=False)
