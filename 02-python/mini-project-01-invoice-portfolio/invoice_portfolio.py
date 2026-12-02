invoices = [
    {"id": "INV-101", "total": 12000, "paid": 4000, "days_overdue": 8},
    {"id": "INV-102", "total": 8000,  "paid": 8000, "days_overdue": 0},
    {"id": "INV-103", "total": 9000,  "paid": 0,    "days_overdue": 0},
    {"id": "INV-104", "total": 15000, "paid": 5000, "days_overdue": 0},
    {"id": "INV-105", "total": 7000,  "paid": 9000, "days_overdue": 0},
    {"id": "INV-106", "total": 10000, "paid": 0,    "days_overdue": 15},
]
status_counts = {
    "PAID": 0,
    "UNPAID": 0,
    "OVERPAID": 0,
    "PARTIALLY_PAID": 0,
    "OVERDUE": 0
}
invalid_count = 0
total_invoiced = 0
total_received = 0
total_outstanding = 0
total_overpayment = 0
overdue_ids = []

if len(invoices) == 0:
    print("No invoices to process.")

for invoice in invoices:
    if(
        "id" not in invoice
        or "total" not in invoice
        or "paid" not in invoice
        or "days_overdue" not in invoice
        or invoice["id"].strip() == ""
        or invoice["total"] <= 0
        or invoice["paid"] < 0
        or invoice["days_overdue"] < 0
    ):
        print(invoice.get("id", "Unknown ID"), "is INVALID")
        invalid_count += 1
        continue
    
    total_invoiced += invoice["total"]
    amount_paid = invoice ["paid"]
    days_overdue = invoice["days_overdue"]

    if amount_paid > invoice["total"]:
        status = "OVERPAID"
    elif amount_paid == invoice["total"]:
        status = "PAID"
    elif days_overdue > 0:
        status = "OVERDUE"
    elif amount_paid > 0:
        status = "PARTIALLY_PAID"
    else:
        status = "UNPAID"
    outstanding_amount = max(invoice["total"] - amount_paid, 0)
    print(f"{invoice['id']}: {status}, Total: {invoice['total']} MKD, Paid: {amount_paid} MKD, Outstanding: {outstanding_amount} MKD, Days Overdue: {days_overdue}")

    status_counts[status] += 1
    total_received += amount_paid
    total_outstanding += outstanding_amount
    total_overpayment += max(amount_paid - invoice ["total"], 0)
    if status == "OVERDUE":
        overdue_ids.append(invoice["id"])

print(f"Status Counts: {status_counts}")
print (f"Total Invoiced: {total_invoiced} MKD")
print (f"Total Received: {total_received} MKD")
print (f"Total Outstanding: {total_outstanding} MKD")
print(f"Total Overpayment: {total_overpayment} MKD")
print(f"Overdue Invoice IDs: {overdue_ids}")
print(f"Invalid records: {invalid_count}")
print(f"Valid records: {len(invoices) - invalid_count}")
if total_invoiced - total_received != total_outstanding:
    print("Note: Total outstanding is not equal to invoiced minus received ")
    print("because overpayments are not applied to other invoices.")