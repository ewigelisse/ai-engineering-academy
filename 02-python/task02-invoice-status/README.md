# Invoice Status Assistant v0.1

## 1. Problem description

This program is a command-line tool that asks the user for the invoice ID, total amount, amount paid and days overdue. It checks that the values are valid and determines the invoice status: OVERPAID, PAID, OVERDUE, PARTIALLY_PAID, UNPAID or INVALID. Finally, it prints a summary with the remaining amount.

## 2. Run instructions

```bash
cd 02-python/task02-invoice-status
python3 invoice_status.py
```

Enter the invoice ID, total amount, amount paid and days overdue when asked.

## 3. Assumptions

- Amounts are whole numbers (integers) in MKD.
- If the user types text instead of a number, the program stops with an error (`ValueError`).
- The program uses synthetic test records only; it is not connected to a real finance system.

## 4. Sample output

```
Invoice ID: T2
Total amount: 12000 MKD
Amount paid: 4000 MKD
Overdue days: 8
Status: OVERDUE
Remaining amount: 8000 MKD
```

All seven acceptance tests (T1–T7) are documented in `test_evidence.txt`.
