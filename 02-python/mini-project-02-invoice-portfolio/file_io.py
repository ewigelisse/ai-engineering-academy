import csv
from pathlib import Path
from invoice_rules import validate_invoice


def load_invoices(file_path):
    invoices = []
    with open(file_path, mode='r', newline='', encoding='utf-8-sig') as csvfile:
        reader = csv.DictReader(csvfile)
        for row_number, row in enumerate(reader, start=2):
            try:
                validated_invoice = validate_invoice(row)
                invoices.append(validated_invoice)
            except ValueError as e:
                raise ValueError(f"Error validating invoice {row.get('invoice_id', 'Unknown')} (row {row_number}): {e}")
    return invoices
    
print(load_invoices("data/invoices.csv"))