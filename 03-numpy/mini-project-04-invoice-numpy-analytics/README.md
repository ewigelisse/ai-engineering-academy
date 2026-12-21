# Invoice Portfolio NumPy Analytics v0.5

Session 06, Mini Project 04: NumPy.

In v0.4 the totals were calculated with Python loops over the Invoice objects. In this version I added a NumPy module. It puts the values of the invoices into arrays and calculates the balances, statuses, overdue invoices, mean, median and a ranking without loops. Checking the values and making payments is still the job of the v0.4 classes.

## Setup

```bash
cd ai-engineering-academy
python3 -m venv .venv            # only the first time
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -r 03-numpy/mini-project-04-invoice-numpy-analytics/requirements.txt
python -c "import numpy as np; print(np.__version__)"
```

I tested it with Python 3.13 and NumPy 2.5.

## How to run

```bash
cd 03-numpy/mini-project-04-invoice-numpy-analytics
python main.py
python main.py --pay-id INV-103 --pay-amount 4000
python -m unittest discover -s tests -v
```

Without arguments the program pays 5,000 MKD on INV-102.

## Files

```
mini-project-04-invoice-numpy-analytics/
├── main.py              # load, analyze, pay, analyze again, save JSON
├── models.py            # Invoice, same as v0.4
├── portfolio.py         # InvoicePortfolio, same as v0.4
├── file_io.py           # CSV and JSON, same as v0.4
├── numpy_analytics.py   # new: the NumPy calculations
├── data/invoices.csv    # the same six invoices
├── outputs/analytics_report.json
├── tests/
│   ├── test_models.py           # Invoice tests from v0.4
│   └── test_numpy_analytics.py  # tests for T01-T12
└── requirements.txt
```

The flow:

```
CSV ──load_portfolio──▶ InvoicePortfolio ──invoices()──▶ build_arrays() ──▶ int64 arrays
                              ▲                                               │
                  apply_payment() (validated)                   balance, status, masks,
                                                               mean/median, lexsort ranking
                                                                              │
                                                            summarize_portfolio() ─▶ JSON
```

## The NumPy functions

| Function | What it does |
|---|---|
| build_arrays(invoices) | makes the arrays invoice_ids, customers, total, paid and days (numbers as int64) and checks that they have the same length |
| calculate_balances(total, paid) | total - paid for every invoice |
| classify_statuses(balance, days) | nested np.where: PAID, then OVERDUE, then UNPAID |
| overdue_mask(balance, days) | (balance > 0) & (days > 0) |
| rank_by_outstanding(ids, balance) | np.lexsort((ids, -balance)): highest balance first, same balance sorted by ID |
| summarize_portfolio(invoices) | all results as normal Python int, float or None |

## Decisions

The arrays are only for the report. A payment never changes an array. It goes through Invoice.apply_payment(), and after that I build the arrays again from the objects. The analytics module never changes an invoice.

Money stays in whole MKD as int64. Only the mean and the median are floats, and I use them just for display.

All arrays are made from the same list in one pass, so position i is the same invoice in every array. If the lengths are ever different, build_arrays() raises an error.

An empty portfolio gives zeros, and None for mean and median. I don't call mean() on an empty array, because that gives NaN.

json.dump can't write NumPy numbers, so I convert them with int(), float() or str() before saving.

With lexsort and the invoice ID as the second key, the ranking is the same on every run, also when two invoices have the same balance.

I only use loops to read values from the objects and to build the dictionaries for the output.

## Output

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

The JSON report has three parts: before_payment, payment and after_payment.

## Tests

29 tests pass. 15 of them are the Invoice tests from v0.4, and 14 are new tests that cover T01-T12. The details are in [test_evidence.md](test_evidence.md).
