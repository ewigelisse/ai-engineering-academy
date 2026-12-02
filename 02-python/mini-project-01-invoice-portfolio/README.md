# Invoice Portfolio Analyzer v0.2

## 1. Purpose

This program is a command-line tool that analyzes a fixed list of six invoices stored in the code. It validates each invoice and assigns a status: OVERPAID, PAID, OVERDUE, PARTIALLY_PAID, UNPAID or INVALID. Finally, it prints a portfolio summary with status counts, totals (invoiced, received, outstanding, overpayment) and the IDs of overdue invoices.

## 2. Requirements

- Python 3.11 or newer
- No external libraries (standard Python only)

## 3. Run instructions

```bash
cd 02-python/mini-project-01-invoice-portfolio
python3 invoice_portfolio.py
```

## 4. Business rules

### a. Validation

An invoice is **INVALID** if:

- any required key (`id`, `total`, `paid`, `days_overdue`) is missing
- `id` is blank
- `total` is 0 or negative
- `paid` or `days_overdue` is negative

Invalid invoices are counted and skipped; they are not added to the totals.

### b. Status

1. **OVERPAID:** paid > total
2. **PAID:** paid == total
3. **OVERDUE:** days_overdue > 0
4. **PARTIALLY_PAID:** paid > 0
5. **UNPAID:** paid == 0

The first matching rule wins. For example, a fully paid invoice with `days_overdue > 0` is **PAID**, not OVERDUE.

## 5. Assumptions

- Amounts are whole numbers (integers) in MKD.
- Overpayments are not applied to other invoices.
- The program uses synthetic test records only; it is not connected to a real finance system.

## 6. Sample output

```text 
INV-101: OVERDUE, Total: 12000 MKD, Paid: 4000 MKD, Outstanding: 8000 MKD, Days Overdue: 8
INV-102: PAID, Total: 8000 MKD, Paid: 8000 MKD, Outstanding: 0 MKD, Days Overdue: 0
INV-103: UNPAID, Total: 9000 MKD, Paid: 0 MKD, Outstanding: 9000 MKD, Days Overdue: 0
INV-104: PARTIALLY_PAID, Total: 15000 MKD, Paid: 5000 MKD, Outstanding: 10000 MKD, Days Overdue: 0
INV-105: OVERPAID, Total: 7000 MKD, Paid: 9000 MKD, Outstanding: 0 MKD, Days Overdue: 0
INV-106: OVERDUE, Total: 10000 MKD, Paid: 0 MKD, Outstanding: 10000 MKD, Days Overdue: 15
Status Counts: {'PAID': 1, 'UNPAID': 1, 'OVERPAID': 1, 'PARTIALLY_PAID': 1, 'OVERDUE': 2}
Total Invoiced: 61000 MKD
Total Received: 26000 MKD
Total Outstanding: 37000 MKD
Total Overpayment: 2000 MKD
Overdue Invoice IDs: ['INV-101', 'INV-106']
Invalid records: 0
Valid records: 6
Note: Total outstanding is not equal to invoiced minus received 
because overpayments are not applied to other invoices.
```

All eight acceptance tests (T1–T8) are documented in `test_evidence.md`.