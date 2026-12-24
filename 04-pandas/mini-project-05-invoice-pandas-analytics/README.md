# Invoice Portfolio Pandas Analytics v0.6

Session 07, Mini Project 05: Pandas.

The program reads a CSV file with some bad rows, separates the valid invoices from the bad ones and calculates the same metrics as v0.5. Every rejected row is saved with its line number and the reason.

## Setup

```bash
cd ai-engineering-academy
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -r 04-pandas/mini-project-05-invoice-pandas-analytics/requirements.txt
```

I tested it with Python 3.13, Pandas 3.1 and NumPy 2.5.

## How to run

```bash
cd 04-pandas/mini-project-05-invoice-pandas-analytics
python main.py
python main.py --input data/invoices_clean.csv --output-dir reports_clean
python -m unittest discover -s tests -v
```

## Files

```
mini-project-05-invoice-pandas-analytics/
├── main.py              # arguments, console output, writes the reports
├── pandas_pipeline.py   # loading, validation and calculations
├── models.py            # Invoice from v0.4, for the comparison with v0.5
├── portfolio.py         # InvoicePortfolio from v0.4, for the same comparison
├── data/
│   ├── invoices_clean.csv   # the six reference invoices
│   └── invoices_raw.csv     # ten rows, four of them are bad
├── reports/
│   ├── validated_invoices.csv
│   ├── rejected_rows.csv
│   └── portfolio_summary.json
└── tests/test_pandas_pipeline.py
```

The data is synthetic. The CSV files are made from the tables in the study guide.

## Cleaning policy

All columns are read as text first, so an ID like 007 keeps its zeros. Spaces around the values are removed. Then a row is rejected if a value is missing, if an amount or overdue_days is not a number, not a whole number or negative, or if paid_mkd is more than total_mkd. A missing amount is never replaced with 0. If a row has more than one problem, all of them are in the reason.

For duplicate IDs the first valid row stays and the later ones are rejected. This is fine for this small fixture, but in real data two rows with the same ID can be a correction, so a person should check them.

source_row is the line number in the CSV file, and the header is line 1. The source file is only read, never changed.

## Why four rows are rejected

| Line | Invoice | Reason |
|---|---|---|
| 8 | INV-103 | the ID is already on line 4 |
| 9 | INV-107 | total_mkd is missing |
| 10 | INV-108 | paid 6,000 is more than total 5,000 |
| 11 | INV-109 | total_mkd is "not_a_number" |

## Results

| Metric | Value |
|---|---|
| Raw / valid / rejected rows | 10 / 6 / 4 |
| Total invoiced | 55,300 MKD |
| Total paid | 21,300 MKD |
| Total outstanding | 34,000 MKD |
| Overdue outstanding | 19,000 MKD |
| PAID / OVERDUE / UNPAID | 2 / 3 / 1 |
| Mean / median outstanding | 5,666.67 / 5,000 MKD |
| Highest balances | INV-104 (15,000), INV-103 (9,000), INV-102 (5,000) |

INV-102 and INV-106 both have 5,000 outstanding. With the same balance, the smaller ID comes first.

## Tests

The tests cover T01-T16. The results are in [test_evidence.md](test_evidence.md).

## Still to do

- R10: summaries by status and by customer. The two functions in pandas_pipeline.py are empty and their tests are skipped.
- R12: comparison with the v0.5 report.
