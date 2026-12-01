invoice_id = input("Enter invoice ID: ").strip()
total_amount = int(input("Enter total amount(MKD): "))
amount_paid = int(input("Already paid(MKD): "))
days_overdue = int(input("Days overdue: "))

if invoice_id == "":
    print("Invalid invoice ID")
elif total_amount <= 0:
    print("Invalid total amount")
elif amount_paid < 0:
    print("Invalid amount paid")
elif days_overdue < 0:
    print("Invalid number of days overdue")
else:
    remaining_amount = max(total_amount - amount_paid, 0)
    if amount_paid > total_amount:
        status = "OVERPAID"
    elif amount_paid == total_amount:
        status = "PAID"
    elif days_overdue > 0:
        status = "OVERDUE"
    elif amount_paid > 0:
        status = "PARTIALLY_PAID"
    else:
        status = "UNPAID"

    print(f"Invoice ID: {invoice_id}")
    print(f"Total amount: {total_amount} MKD")
    print(f"Amount paid: {amount_paid} MKD")
    print(f"Overdue days: {days_overdue}")
    print(f"Status: {status}")
    print(f"Remaining amount: {remaining_amount} MKD")