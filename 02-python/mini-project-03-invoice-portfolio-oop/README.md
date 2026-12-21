# Invoice Portfolio Analyzer v0.4

Session 05 — Mini Project 03 (Python OOP fundamentals)

## 1. Purpose

v0.4 refactors the file-driven v0.3 analyzer into business objects. The CSV/JSON behavior and
all fixture results stay the same. New in this version: invoices protect their own rules,
payments go through a validated method, and the report is recomputed after a payment.

## 2. Requirements

- Python 3.11 or newer
- Standard library only

## 3. Project structure

```
mini-project-03-invoice-portfolio-oop/
├── main.py           # application: arguments, console output, error messages
├── models.py         # Invoice class
├── portfolio.py      # InvoicePortfolio class
├── file_io.py        # CSV -> InvoicePortfolio, report -> JSON
├── data/
│   └── invoices.csv  # synthetic fixture (same as v0.3)
├── outputs/
│   └── summary.json  # generated report (after payment)
└── tests/
    ├── test_invoice.py     # Invoice behavior and validation
    └── test_portfolio.py   # portfolio totals, loader and full app
```

## 4. Class design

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

**Composition, not inheritance:** a portfolio *contains* invoices; it is not a kind of
invoice. The portfolio keeps its dictionary internal and offers methods to add, find and pay.

| Component | Owns | Does not own |
|---|---|---|
| `Invoice` | Rules for one invoice: validation, balance, status, payments | Files, other invoices |
| `InvoicePortfolio` | Unique IDs, lookups, totals, status counts | CSV parsing, user input |
| `file_io.py` | Turning CSV text into objects; writing JSON | Business rules |
| `main.py` | Connecting the steps and reporting errors | Calculations |

### Encapsulation

- All fields are stored with a leading underscore and exposed through read-only properties.
  `invoice.paid_amount = 0`, `invoice.balance = 0` or `invoice.status = "PAID"` raise
  `AttributeError`.
- `balance` and `status` are computed every time, so they can never be out of date.
- The only way to change money is `apply_payment(amount)`. It checks everything *before*
  changing `_paid_amount`, so a failed payment leaves the invoice unchanged.

## 5. Business rules

1. Amounts and days are whole numbers (`int`); `bool`, `float`, strings, negatives are rejected.
2. Invoice ID and customer must not be empty; IDs are unique in a portfolio.
3. `0 <= paid_amount <= total_amount`, `days_overdue >= 0`.
4. `balance = total_amount - paid_amount`.
5. Status: PAID if balance is 0, else OVERDUE if `days_overdue > 0`, else UNPAID.
6. `apply_payment(amount)` accepts only a positive `int` that is not larger than the balance.
7. A failed payment raises `ValueError` and changes nothing.
8. Totals are always calculated from the current object state.

Unknown invoice IDs raise `KeyError("Unknown invoice_id ...")`.

## 6. How to run

```bash
cd 02-python/mini-project-03-invoice-portfolio-oop
python3 main.py
```

By default it pays 5,000 MKD on INV-102. Other options:

```bash
python3 main.py --input data/invoices.csv --output outputs/summary.json --pay-id INV-103 --pay-amount 4000
```

Run the tests:

```bash
python3 -m unittest discover -s tests -v
```

## 7. Sample output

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

`outputs/summary.json` after the payment:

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

## 8. Tests

29 unit tests pass and cover all twelve acceptance scenarios (T01–T12). See
[`test_evidence.md`](test_evidence.md).

## 9. What changed from v0.3

- Invoice dictionaries became `Invoice` objects that cannot hold invalid values.
- The list of invoices became `InvoicePortfolio`, which blocks duplicate IDs and owns the totals.
- Payments are new: they only go through `apply_payment()`, and failed payments do not change state.
- The JSON report keeps exactly the same keys as v0.3 (backwards compatible).
- The business objects are tested without any CSV file.
