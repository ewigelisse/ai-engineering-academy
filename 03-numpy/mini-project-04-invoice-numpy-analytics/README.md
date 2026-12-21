# Invoice Portfolio NumPy Analytics v0.5

Session 06 — Mini Project 04 (NumPy fundamentals)

## 1. Problem

v0.4 calculated portfolio totals with Python loops over `Invoice` objects. v0.5 adds a
NumPy reporting layer: it turns the validated invoices into aligned arrays and computes
balances, statuses, overdue masks, statistics and a ranking with vectorized operations.
Validation and payments still belong to the v0.4 business classes.

## 2. Setup

```bash
cd ai-engineering-academy
python3 -m venv .venv            # only once
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -r 03-numpy/mini-project-04-invoice-numpy-analytics/requirements.txt
python -c "import numpy as np; print(np.__version__)"
```

Tested with Python 3.13 and NumPy 2.5.

## 3. Commands

```bash
cd 03-numpy/mini-project-04-invoice-numpy-analytics
python main.py                                         # pays 5,000 MKD on INV-102
python main.py --pay-id INV-103 --pay-amount 4000      # another payment
python -m unittest discover -s tests -v                # run all tests
```

## 4. Architecture

```
mini-project-04-invoice-numpy-analytics/
├── main.py              # CLI: load -> analyze -> pay -> analyze again -> export JSON
├── models.py            # Invoice (from v0.4, unchanged)
├── portfolio.py         # InvoicePortfolio (from v0.4, unchanged)
├── file_io.py           # CSV -> InvoicePortfolio, JSON export (from v0.4, unchanged)
├── numpy_analytics.py   # NEW: NumPy calculations
├── data/invoices.csv    # synthetic fixture (same six invoices)
├── outputs/analytics_report.json
├── tests/
│   ├── test_models.py           # Invoice tests from v0.4
│   └── test_numpy_analytics.py  # acceptance tests T01–T12
└── requirements.txt
```

Flow:

```
CSV ──load_portfolio──▶ InvoicePortfolio ──invoices()──▶ build_arrays() ──▶ int64 arrays
                              ▲                                               │
                  apply_payment() (validated)                   balance, status, masks,
                                                               mean/median, lexsort ranking
                                                                              │
                                                            summarize_portfolio() ─▶ JSON
```

## 5. NumPy functions

| Function | What it does |
|---|---|
| `build_arrays(invoices)` | Aligned arrays `invoice_ids`, `customers`, `total`, `paid`, `days` (`int64` for numbers); checks all have the same shape |
| `calculate_balances(total, paid)` | `total - paid` element-wise |
| `classify_statuses(balance, days)` | Nested `np.where`: PAID → OVERDUE → UNPAID |
| `overdue_mask(balance, days)` | `(balance > 0) & (days > 0)` |
| `rank_by_outstanding(ids, balance)` | `np.lexsort((ids, -balance))`: highest balance first, ties by ID |
| `summarize_portfolio(invoices)` | All metrics as plain Python `int` / `float` / `None` |

## 6. Design decisions

- **Objects own the rules, arrays only report.** Arrays are rebuilt from the `Invoice` objects
  every time. A payment never edits an array; it goes through `Invoice.apply_payment()`, and
  then the arrays are built again. The analytics module never changes an invoice.
- **Exact money.** Amounts stay `int64` whole MKD. Only the mean and median are floats, and they
  are only used for display.
- **Order is preserved.** All arrays come from the same list in one pass, so position `i` is the
  same invoice in every array. A shape check raises an error if they ever differ.
- **No NaN for an empty portfolio.** An empty list returns zeros and `None` for mean/median
  instead of calling `mean()` on an empty array.
- **JSON-safe.** Every NumPy scalar is converted with `int()`, `float()` or `str()` before export.
- **Deterministic ranking.** `lexsort` with the invoice ID as a second key gives the same order
  on every run, even when balances are equal.
- Loops are only used to read values from objects and to build output dictionaries.

## 7. Sample output

```text
Invoice Portfolio NumPy Analytics v0.5

Before payment:
  Invoice count:        6
  Total invoiced:       55,300 MKD
  Total paid:           21,300 MKD
  Total outstanding:    34,000 MKD
  Overdue outstanding:  19,000 MKD
  PAID / OVERDUE / UNPAID: 2 / 3 / 1
  Average outstanding:  5,666.67 MKD
  Median outstanding:   5,000.00 MKD
  Overdue invoices:
    INV-102 Delta        5,000 MKD  12 days
    INV-103 Atlas        9,000 MKD  5 days
    INV-106 Helios       5,000 MKD  30 days
  Ranking by outstanding:
    1. INV-104  15,000 MKD  UNPAID
    2. INV-103   9,000 MKD  OVERDUE
    3. INV-102   5,000 MKD  OVERDUE
    4. INV-106   5,000 MKD  OVERDUE
    5. INV-101       0 MKD  PAID
    6. INV-105       0 MKD  PAID

Applied payment of 5,000 MKD to INV-102

After payment:
  Invoice count:        6
  Total invoiced:       55,300 MKD
  Total paid:           26,300 MKD
  Total outstanding:    29,000 MKD
  Overdue outstanding:  14,000 MKD
  PAID / OVERDUE / UNPAID: 3 / 2 / 1
  Average outstanding:  4,833.33 MKD
  Median outstanding:   2,500.00 MKD
  Overdue invoices:
    INV-103 Atlas        9,000 MKD  5 days
    INV-106 Helios       5,000 MKD  30 days
  Ranking by outstanding:
    1. INV-104  15,000 MKD  UNPAID
    2. INV-103   9,000 MKD  OVERDUE
    3. INV-106   5,000 MKD  OVERDUE
    4. INV-101       0 MKD  PAID
    5. INV-102       0 MKD  PAID
    6. INV-105       0 MKD  PAID

Report saved to outputs/analytics_report.json
```

The JSON report contains `before_payment`, `payment` and `after_payment`.

## 8. Tests

29 tests pass: 15 `Invoice` tests from v0.4 and 14 analytics tests that cover T01–T12.
See [`test_evidence.md`](test_evidence.md).
