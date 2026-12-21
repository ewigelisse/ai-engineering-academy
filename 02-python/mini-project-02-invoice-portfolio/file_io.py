import csv
import json
from pathlib import Path
from invoice_rules import validate_invoice

REQUIRED_FIELDS = ["invoice_id", "customer", "total_amount", "paid_amount", "days_overdue"]

def load_invoices(file_path):
    invoices = []
    seen_ids = []
    with open(file_path, mode='r', newline='', encoding='utf-8-sig') as csvfile:
        reader = csv.DictReader(csvfile)
        if reader.fieldnames != REQUIRED_FIELDS:
            raise ValueError(f"Invalid header: expected {REQUIRED_FIELDS}, got {reader.fieldnames}")
        for row_number, row in enumerate(reader, start=2):
            try:
                validated_invoice = validate_invoice(row)
            except ValueError as e:
                raise ValueError(f"Error validating invoice {row.get('invoice_id', 'Unknown')} (row {row_number}): {e}")
            if validated_invoice["invoice_id"] in seen_ids:         
                raise ValueError(f"Duplicate invoice_id {validated_invoice['invoice_id']} (row {row_number})")
            seen_ids.append(validated_invoice["invoice_id"])
            invoices.append(validated_invoice)
    return invoices

def save_report(report, file_path):
    output_path = Path(file_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open(mode='w', encoding='utf-8') as jsonfile:
        json.dump(report, jsonfile, indent=2, ensure_ascii=False)
