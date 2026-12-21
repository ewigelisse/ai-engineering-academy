# Invoice Portfolio Analyzer v0.3

Session 04 — Mini Project 02 (functions, modules, exceptions and file operations)

## 1. Purpose

A command-line tool that reads a synthetic invoice portfolio from a CSV file, validates every
row, calculates balances and statuses, summarizes the portfolio and writes a JSON report.
If the input file is missing or any row is invalid, the program stops with a clear error
message and exit code 1, and no new report is written.

## 2. Requirements

- Python 3.11 or newer
- No external libraries (standard library only: `csv`, `json`, `pathlib`, `argparse`, `unittest`)

## 3. Project structure

```
mini-project-02-invoice-portfolio/
├── main.py            # application: arguments, error messages, console report
├── invoice_rules.py   # validation, business rules, portfolio summary (no file access)
├── file_io.py         # load_invoices() from CSV, save_report() to JSON
├── data/
│   └── invoices.csv   # synthetic fixture (6 invoices)
├── outputs/
│   └── summary.json   # generated report
└── tests/
    └── test_acceptance.py   # acceptance tests T01–T09
```

| Layer | Functions | Responsibility |
|---|---|---|
| Validation | `parse_amount()`, `validate_invoice()` | Reject empty, malformed or negative fields |
| Business rules | `calculate_balance()`, `classify_invoice()` | Result for one invoice |
| Portfolio logic | `summarize_invoices()` and helpers | Totals and status counts |
| Input/output | `load_invoices()`, `save_report()` | Read CSV, write JSON |
| Application | `main()` | Connect the steps and show feedback |

## 4. How to run

```bash
cd 02-python/mini-project-02-invoice-portfolio
python3 main.py
```

Optional arguments:

```bash
python3 main.py --input data/invoices.csv --output outputs/summary.json
```

Run the tests:

```bash
python3 -m unittest discover -s tests -v
```

## 5. Validation rules

| Column | Rule |
|---|---|
| header | Must be exactly `invoice_id,customer,total_amount,paid_amount,days_overdue` |
| `invoice_id` | Not empty; unique in the file |
| `customer` | Not empty |
| `total_amount` | Whole number, >= 0 |
| `paid_amount` | Whole number, >= 0, <= `total_amount` |
| `days_overdue` | Whole number, >= 0 |

Error messages include the invoice ID and the CSV row number, for example:

```
Error: invalid input file: Error validating invoice INV-2 (row 3): Invalid total_amount: '12.5'
```

## 6. Business rules

1. Balance = `total_amount - paid_amount`
2. Balance 0 → **PAID** (even when `days_overdue > 0`)
3. Otherwise `days_overdue > 0` → **OVERDUE**
4. Otherwise → **UNPAID**
5. Overdue outstanding = sum of balances of OVERDUE invoices
6. All totals are calculated from the file at runtime; nothing is hardcoded.

## 7. Sample output

```text
Invoice Portfolio Analyzer v0.3
----------------------------------------
INV-101 (Northwind): PAID, balance 0 MKD
INV-102 (Delta): OVERDUE, balance 5,000 MKD
INV-103 (Atlas): OVERDUE, balance 9,000 MKD
INV-104 (Novus): UNPAID, balance 15,000 MKD
INV-105 (Orion): PAID, balance 0 MKD
INV-106 (Helios): OVERDUE, balance 5,000 MKD
----------------------------------------
Invoice count:       6
Total invoiced:      55,300 MKD
Total paid:          21,300 MKD
Total outstanding:   34,000 MKD
Overdue outstanding: 19,000 MKD
Status counts:       PAID 2, OVERDUE 3, UNPAID 1
Report saved to outputs/summary.json
```

`outputs/summary.json`:

```json
{
  "invoice_count": 6,
  "total_invoiced_mkd": 55300,
  "total_paid_mkd": 21300,
  "total_outstanding_mkd": 34000,
  "overdue_outstanding_mkd": 19000,
  "status_counts": {
    "PAID": 2,
    "OVERDUE": 3,
    "UNPAID": 1
  }
}
```

## 8. Test results

All nine acceptance tests pass (10 unittest cases, T08 is split into duplicate ID and missing
header). Details are in [`test_evidence.md`](test_evidence.md).

## 9. Reflection: what improved from v0.2

- The invoices are no longer hardcoded in the script; they come from a CSV file.
- Logic is split into small functions and three modules, so the rules can be tested without files.
- Invalid data now stops the run with a precise message (row number + invoice ID) instead of
  being silently skipped, so the report can never show misleading totals.
- The summary is exported as JSON, which later tools (APIs, dashboards) can read.
- Tests are automated with `unittest` instead of being checked by hand.
