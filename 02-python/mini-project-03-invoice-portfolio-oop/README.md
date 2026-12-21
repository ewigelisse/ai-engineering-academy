# Invoice Portfolio Analyzer v0.4

Session 05, Mini Project 03: Python OOP.

In this version I moved the v0.3 code into classes. The CSV input, the JSON report and the results for the fixture are the same as in v0.3. What is new: an invoice checks its own values, a payment can only be made with apply_payment(), and the report is calculated again after the payment.

It needs Python 3.11 or newer and only the standard library.

## Files

```
mini-project-03-invoice-portfolio-oop/
├── main.py           # arguments, console output, error messages
├── models.py         # Invoice
├── portfolio.py      # InvoicePortfolio
├── file_io.py        # CSV to InvoicePortfolio, report to JSON
├── data/invoices.csv # same six invoices as v0.3
├── outputs/summary.json
└── tests/
    ├── test_invoice.py
    └── test_portfolio.py
```

## Classes

```
┌──────────────────────────────┐        contains 0..n      ┌──────────────────────────────┐
│ InvoicePortfolio             │ ◆───────────────────────▶ │ Invoice                      │
├──────────────────────────────┤                           ├──────────────────────────────┤
│ _invoices: dict[id, Invoice] │                           │ invoice_id, customer (ro)    │
├──────────────────────────────┤                           │ total_amount, paid_amount    │
│ add_invoice(invoice)         │                           │ days_overdue (ro)            │
│ get_invoice(invoice_id)      │                           │ balance  (computed)          │
│ apply_payment(id, amount)    │                           │ status   (computed)          │
│ invoices(), count()          │                           ├──────────────────────────────┤
│ total_invoiced, total_paid   │                           │ apply_payment(amount)        │
│ total_outstanding            │                           └──────────────────────────────┘
│ overdue_outstanding          │
│ status_counts, summary()     │
└──────────────────────────────┘
```

A portfolio contains invoices, it is not a kind of invoice, so I used composition and no inheritance. The portfolio keeps its dictionary private and has methods to add, find and pay invoices.

Invoice is responsible for one invoice: checking the values, the balance, the status and payments. It doesn't know about files. InvoicePortfolio makes sure the IDs are unique and calculates the totals and status counts, but it doesn't read CSV or ask the user anything. file_io.py turns CSV text into objects and writes JSON, and main.py connects these parts and prints errors.

All fields of Invoice start with an underscore, and they can only be read through properties. If you try `invoice.paid_amount = 0`, `invoice.balance = 0` or `invoice.status = "PAID"`, Python raises AttributeError. Balance and status are calculated every time you read them, so they can't be out of date. apply_payment() checks the amount first and only then changes `_paid_amount`, so a payment that fails leaves the invoice as it was.

## Rules

- Amounts and days must be int. bool, float, strings and negative numbers are rejected.
- Invoice ID and customer can't be empty, and an ID can be in the portfolio only once.
- paid_amount is between 0 and total_amount, days_overdue is 0 or more.
- Balance is total_amount minus paid_amount. Status is PAID when the balance is 0, otherwise OVERDUE when days_overdue is more than 0, otherwise UNPAID.
- apply_payment() accepts a positive int that is not larger than the balance. If not, it raises ValueError and nothing changes.
- An unknown invoice ID raises KeyError.

## How to run

```bash
cd 02-python/mini-project-03-invoice-portfolio-oop
python3 main.py
python3 main.py --pay-id INV-103 --pay-amount 4000
python3 -m unittest discover -s tests -v
```

Without arguments the program pays 5,000 MKD on INV-102.

## Output

```text
Invoice Portfolio Analyzer v0.4
Before payment:
  Invoice count:       6
  Total invoiced:      55,300 MKD
  Total paid:          21,300 MKD
  Total outstanding:   34,000 MKD
  Overdue outstanding: 19,000 MKD
  PAID / OVERDUE / UNPAID: 2 / 3 / 1

Lookup INV-102:
  INV-102 (Delta): balance 5,000 MKD, status OVERDUE
Applied payment of 5,000 MKD:
  INV-102 (Delta): balance 0 MKD, status PAID

After payment:
  Invoice count:       6
  Total invoiced:      55,300 MKD
  Total paid:          26,300 MKD
  Total outstanding:   29,000 MKD
  Overdue outstanding: 14,000 MKD
  PAID / OVERDUE / UNPAID: 3 / 2 / 1

Report saved to outputs/summary.json
```

outputs/summary.json after the payment:

```json
{
  "invoice_count": 6,
  "total_invoiced_mkd": 55300,
  "total_paid_mkd": 26300,
  "total_outstanding_mkd": 29000,
  "overdue_outstanding_mkd": 14000,
  "status_counts": {
    "PAID": 3,
    "OVERDUE": 2,
    "UNPAID": 1
  }
}
```

## Tests

29 unit tests pass and they cover all twelve acceptance scenarios (T01-T12). The details are in [test_evidence.md](test_evidence.md).

## Changes from v0.3

The invoice dictionaries are now Invoice objects, and an Invoice with wrong values can't be created. The list became InvoicePortfolio, which blocks duplicate IDs and calculates the totals. Payments are new in this version. The JSON report has the same keys as in v0.3, and I can test the classes without any CSV file.
