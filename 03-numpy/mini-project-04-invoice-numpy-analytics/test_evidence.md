# Test Evidence — Invoice Portfolio NumPy Analytics v0.5

Run with: `python -m unittest discover -s tests -v`
Result: **29 tests, all passing** (Python 3.13, NumPy 2.5).

| ID | Scenario | Expected | Covered by | Result |
|---|---|---|---|---|
| T01 | Initial six-invoice fixture | 55,300 / 21,300 / 34,000 | `test_t01_totals` | PASS |
| T02 | Overdue mask | INV-102, INV-103, INV-106; 19,000 MKD | `test_t02_overdue_mask` | PASS |
| T03 | Status counts | PAID 2, OVERDUE 3, UNPAID 1 | `test_t03_status_counts` | PASS |
| T04 | Mean and median | ≈ 5,666.67; 5,000 | `test_t04_mean_and_median` | PASS |
| T05 | Ranking | INV-104, INV-103, then INV-102 before INV-106 (tie by ID) | `test_t05_ranking_with_tie_break` | PASS |
| T06 | Pay INV-102 via `Invoice.apply_payment()` | INV-102 PAID; overdue 14,000 | `test_t06_inv_102_becomes_paid` | PASS |
| T07 | Totals after payment | Paid 26,300; outstanding 29,000 | `test_t07_updated_totals` | PASS |
| T08 | Empty portfolio | Zeros; average and median `None` | `test_t08_empty_portfolio` | PASS |
| T09 | JSON export | No NumPy serialization error | `test_t09_json_serializable_plain_types` | PASS |
| T10 | Invalid invoice values | `ValueError` | `test_t10_invalid_invoice_values_rejected` | PASS |
| T11 | Report without payment | Invoice state unchanged | `test_t11_report_does_not_change_invoices` | PASS |
| T12 | Shapes and alignment | All arrays `(6,)`, `int64`, same order as invoices | `test_t12_arrays_aligned_and_int64` | PASS |

Extra: `test_vectorized_helpers` checks the NumPy helper functions directly, and
`test_app_writes_before_and_after_report` runs `main()` end to end.

## Before / after payment

| Metric | Before | After 5,000 MKD on INV-102 |
|---|---|---|
| Total invoiced | 55,300 | 55,300 |
| Total paid | 21,300 | 26,300 |
| Total outstanding | 34,000 | 29,000 |
| Overdue outstanding | 19,000 | 14,000 |
| PAID / OVERDUE / UNPAID | 2 / 3 / 1 | 3 / 2 / 1 |
| INV-102 outstanding | 5,000 | 0 |
| Mean outstanding | 5,666.67 | 4,833.33 |
| Median outstanding | 5,000 | 2,500 |

## Test run output

```text
Ran 29 tests in 0.021s

OK
```
