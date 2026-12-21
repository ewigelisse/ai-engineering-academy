# Test Evidence — Invoice Portfolio Analyzer v0.3

Automated tests: `tests/test_acceptance.py`
Run with: `python3 -m unittest discover -s tests -v`

The tests for invalid input write temporary CSV files in a temp folder, so the original
`data/invoices.csv` fixture is never changed.

| Test | Input / condition | Expected | Observed | Result |
|---|---|---|---|---|
| T01 | Provided six-row fixture | All eight metrics match | 6 / 55,300 / 21,300 / 34,000 / 19,000; PAID 2, OVERDUE 3, UNPAID 1 | PASS |
| T02 | total 5000, paid 5000, days 7 | PAID | PAID | PASS |
| T03 | total 5000, paid 1000, days 0 | UNPAID | UNPAID | PASS |
| T04 | total 5000, paid 1000, days 2 | OVERDUE | OVERDUE | PASS |
| T05 | paid 2000 > total 1000 | Reject file | Exit 1, "paid_amount cannot exceed total_amount", no report | PASS |
| T06 | `total_amount` = `12.5` on row 3 | Reject with row context | Exit 1, message names INV-2 and row 3, no report | PASS |
| T07 | Input CSV does not exist | Clear error, no report | Exit 1, "input file not found", no report | PASS |
| T08 | Duplicate ID / missing `days_overdue` header | Reject | Exit 1, "Duplicate invoice_id INV-1" / "Invalid header" | PASS |
| T09 | Header only, no rows | Zero totals and counts | Exit 0, JSON with all zeros | PASS |

## Test run output

```text
test_t01_fixture_metrics ... ok
test_t02_fully_paid_with_overdue_days_is_paid ... ok
test_t03_partial_payment_not_overdue_is_unpaid ... ok
test_t04_partial_payment_overdue_is_overdue ... ok
test_t05_paid_greater_than_total_rejected ... ok
test_t06_malformed_number_has_row_context ... ok
test_t07_missing_file ... ok
test_t08a_duplicate_id_rejected ... ok
test_t08b_missing_header_rejected ... ok
test_t09_header_only_gives_zero_report ... ok

----------------------------------------------------------------------
Ran 10 tests in 0.005s

OK
```

## Manual check: missing file

```text
$ python3 main.py --input nope.csv
Error: input file not found: nope.csv
No new report was written; any existing summary.json is out of date.
$ echo $?
1
```
