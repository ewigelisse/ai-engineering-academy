# Test Evidence — Invoice Portfolio Analyzer v0.4

Run with: `python3 -m unittest discover -s tests -v`
Result: **29 tests, all passing.**

## Acceptance scenarios

| Test | Scenario | Expected | Covered by | Result |
|---|---|---|---|---|
| T01 | Load six CSV records | Same totals as v0.3 | `test_t01_fixture_matches_v03` | PASS |
| T02 | Pay 5,000 MKD on INV-102 | Balance 0, PAID, totals update | `test_t02_payment_settles_invoice`, `test_t02_payment_updates_totals` | PASS |
| T03 | Pay 1 MKD on fully paid INV-101 | ValueError, no change | `test_t03_payment_on_fully_paid_invoice_rejected` | PASS |
| T04 | Pay 0 or negative | ValueError, no change | `test_t04_zero_or_negative_payment_rejected` | PASS |
| T05 | Pay float, string or bool | ValueError, no change | `test_t05_float_string_bool_payment_rejected` | PASS |
| T06 | paid > total | ValueError at construction | `test_t06_paid_greater_than_total_rejected` | PASS |
| T07 | Negative overdue days | ValueError at construction | `test_t07_negative_overdue_days_rejected` | PASS |
| T08 | Duplicate invoice ID | ValueError, count stays 6 | `test_t08_duplicate_id_rejected_count_unchanged` | PASS |
| T09 | Unknown ID lookup | KeyError | `test_t09_unknown_id_raises_key_error` | PASS |
| T10 | Fully paid, days_overdue 7 | PAID | `test_t10_fully_paid_with_overdue_days_is_paid` | PASS |
| T11 | Header-only CSV | Count 0, all totals 0 | `test_t11_empty_valid_csv` | PASS |
| T12 | Export after valid payment | JSON shows current state | `test_t12_report_after_payment` | PASS |

Extra checks:

- `test_failed_second_payment_changes_no_totals` — a second payment to INV-102 fails and the summary is identical.
- `test_paid_plus_outstanding_equals_invoiced` — paid + outstanding = invoiced after every payment.
- `test_amounts_are_read_only` — assigning `balance`, `status` or `paid_amount` raises `AttributeError`.
- `test_failed_payment_writes_no_report` — the app exits with code 1 and writes no JSON.

## Before / after payment (verified against the fixture)

| Metric | Before | After 5,000 MKD on INV-102 |
|---|---|---|
| Total invoiced | 55,300 | 55,300 |
| Total paid | 21,300 | 26,300 |
| Total outstanding | 34,000 | 29,000 |
| Overdue outstanding | 19,000 | 14,000 |
| PAID / OVERDUE / UNPAID | 2 / 3 / 1 | 3 / 2 / 1 |
| INV-102 balance | 5,000 | 0 |

## Test run output

```text
Ran 29 tests in 0.005s

OK
```
