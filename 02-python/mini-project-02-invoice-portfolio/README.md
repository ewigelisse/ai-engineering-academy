# Invoice Portfolio Analyzer v0.3

Session 04, Mini Project 02: functions, modules, exceptions and file operations.

The program reads invoices from a CSV file, checks every row, calculates the balance and status of each invoice and writes a summary to a JSON file. If the file is missing or one row is wrong, it prints what is wrong, exits with code 1 and doesn't write a new report.

It needs Python 3.11 or newer. I only used the standard library (csv, json, pathlib, argparse, unittest).

## Files

```
mini-project-02-invoice-portfolio/
├── main.py            # reads arguments, prints the report and the errors
├── invoice_rules.py   # validation and business rules, no file access here
├── file_io.py         # load_invoices() reads the CSV, save_report() writes JSON
├── data/invoices.csv  # six synthetic invoices
├── outputs/summary.json
└── tests/test_acceptance.py
```

invoice_rules.py has parse_amount() and validate_invoice() for checking the values, calculate_balance() and classify_invoice() for one invoice, and summarize_invoices() for the totals. Because this module doesn't open any files, I can test the rules with plain dictionaries.

## How to run

```bash
cd 02-python/mini-project-02-invoice-portfolio
python3 main.py
python3 main.py --input data/invoices.csv --output outputs/summary.json
python3 -m unittest discover -s tests -v
```

## Rules

The header must be exactly `invoice_id,customer,total_amount,paid_amount,days_overdue`. In every row:

| Column | Rule |
|---|---|
| invoice_id | not empty, unique in the file |
| customer | not empty |
| total_amount | whole number, 0 or more |
| paid_amount | whole number, 0 or more, not more than total_amount |
| days_overdue | whole number, 0 or more |

The error message shows the invoice ID and the row number, for example:

```
Error: invalid input file: Error validating invoice INV-2 (row 3): Invalid total_amount: '12.5'
```

The balance is total_amount minus paid_amount. An invoice with balance 0 is PAID, even if days_overdue is more than 0. Otherwise it is OVERDUE when days_overdue is more than 0, and UNPAID when it is 0. Overdue outstanding is the sum of the balances of the OVERDUE invoices. All totals come from the file when the program runs, nothing is typed into the code.

## Output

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

outputs/summary.json:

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

## Tests

All nine acceptance tests pass. There are 10 unittest cases because I split T08 into a duplicate ID test and a missing header test. The results are in [test_evidence.md](test_evidence.md).

## Changes from v0.2

In v0.2 the invoices were written in the code. Now they come from a CSV file, and the code is split into small functions in three modules. v0.2 skipped invalid invoices and still printed totals. v0.3 stops at the first bad row and says where it is, so the report never shows wrong numbers. The summary is also saved as JSON now, and the tests run with unittest instead of me checking them by hand.
