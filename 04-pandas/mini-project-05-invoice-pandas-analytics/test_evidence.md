# Test evidence for v0.6

Command: `python -m unittest discover -s tests -v`

28 tests: 26 pass, 2 are skipped because R10 (grouping) is not written yet.

| ID | Scenario | Result | Status |
|---|---|---|---|
| T01 | Load the raw CSV | 10 rows, all required columns | PASS |
| T02 | Spaces around the customer of INV-102 | "Delta" | PASS |
| T03 | Second INV-103 | line 8 rejected, line 4 kept | PASS |
| T04 | INV-107 without total | rejected, "missing total_mkd" | PASS |
| T05 | INV-108 paid more than total | rejected, "paid_mkd exceeds total_mkd" | PASS |
| T06 | INV-109 with text as total | rejected, "invalid total_mkd" | PASS |
| T07 | Cleaning result | 6 valid, 4 rejected | PASS |
| T08 | Totals | 55,300 invoiced, 21,300 paid | PASS |
| T09 | Outstanding and overdue | 34,000 and 19,000 | PASS |
| T10 | Status counts | PAID 2, OVERDUE 3, UNPAID 1 | PASS |
| T11 | Mean and median | 5,666.67 and 5,000 | PASS |
| T12 | Highest balances | INV-104, INV-103, INV-102 | PASS |
| T13 | Overdue invoices | INV-102, INV-103, INV-106 | PASS |
| T14 | Missing column | error names overdue_days, exit code 1, no report | PASS |
| T15 | CSV with only a header | zeros, mean and median are null | PASS |
| T16 | Export and reload | three files, counts match, source file unchanged | PASS |

Other tests check negative, decimal and missing values, a duplicate ID with extra spaces, blank lines in the CSV, IDs with leading zeros, a missing input file and a file without bad rows.
