def parse_amount(value, field_name):
    try:
        amount = int(value)
    except ValueError as exc:
        raise ValueError(f"Invalid {field_name}: {value!r}") from exc
    except TypeError as exc:
        raise ValueError(f"Invalid type for {field_name}: {value!r}. Must be a number.") from exc
    if amount < 0:
        raise ValueError(f"{field_name} cannot be negative")
    return amount

def validate_invoice(row):
    # A short CSV row gives None for missing columns, so check that too.
    if row["invoice_id"] is None or row["invoice_id"].strip() == "":
        raise ValueError("invoice_id cannot be empty")
    if row["customer"] is None or row["customer"].strip() == "":
        raise ValueError("customer cannot be empty")

    total = parse_amount(row["total_amount"], "total_amount")
    paid = parse_amount(row["paid_amount"], "paid_amount")
    days = parse_amount(row["days_overdue"], "days_overdue")

    if paid > total:
        raise ValueError("paid_amount cannot exceed total_amount")

    return {
        "invoice_id": row["invoice_id"].strip(),
        "customer": row["customer"].strip(),
        "total_amount": total,
        "paid_amount": paid,
        "days_overdue": days,
    }

def calculate_balance(invoice):
    return invoice["total_amount"] - invoice["paid_amount"]

def classify_invoice(invoice):
    balance = calculate_balance(invoice)
    if balance == 0:
        return "PAID"
    elif invoice["days_overdue"] > 0:
        return "OVERDUE"
    else:
        return "UNPAID"

def total_invoiced_mkd(invoices):
    total = 0
    for invoice in invoices:
        total += invoice["total_amount"]
    return total
def total_paid_mkd(invoices):
    total = 0
    for invoice in invoices:
        total += invoice["paid_amount"]
    return total
def total_outstanding_mkd(invoices):
    total = 0
    for invoice in invoices:
        total += calculate_balance(invoice)
    return total
def overdue_outstanding_mkd(invoices):
    total = 0
    for invoice in invoices:
        if classify_invoice(invoice) == "OVERDUE":
            total += calculate_balance(invoice)
    return total
def status_counts(invoices):
    counts = {"PAID": 0, "OVERDUE": 0, "UNPAID": 0}
    for invoice in invoices:
        classification = classify_invoice(invoice)
        counts[classification] += 1
    return counts
def summarize_invoices(invoices):
    summary = {
        "invoice_count": len(invoices),
        "total_invoiced_mkd": total_invoiced_mkd(invoices),
        "total_paid_mkd": total_paid_mkd(invoices),
        "total_outstanding_mkd": total_outstanding_mkd(invoices),
        "overdue_outstanding_mkd": overdue_outstanding_mkd(invoices),
        "status_counts": status_counts(invoices)
    }
    return summary
