# Test Evidence — Invoice Portfolio Analyzer v0.2

Program: `invoice_portfolio.py`
Run with: `python3 invoice_portfolio.py`

Each test starts from the baseline six-invoice dataset (section 11.1). For T3–T8 the test record(s) were added to the end of the list, the program was run, and the record(s) were removed again. The baseline dataset was restored before submission.

## Summary

| Test | Scenario | Expected | Observed | Result |
|---|---|---|---|---|
| T1 | Baseline six invoices | 6/0 records; 61,000 / 26,000 / 37,000 / 2,000; overdue INV-101, INV-106 | Same | PASS |
| T2 | Empty invoice list | Zero totals; no crash | "No invoices to process.", all totals 0 | PASS |
| T3 | Added invoice with total = 0 | INVALID; excluded from totals | INV-T3 INVALID; totals unchanged | PASS |
| T4 | Added invoice with paid = -50 | INVALID; excluded from totals | INV-T4 INVALID; totals unchanged | PASS |
| T5 | Added fully paid invoice with days_overdue > 0 | PAID wins by priority | INV-T5 PAID | PASS |
| T6 | Added partly paid overdue invoice | OVERDUE; outstanding > 0 | INV-T6 OVERDUE, outstanding 4,000 | PASS |
| T7 | Added overpaid invoice with days_overdue > 0 | OVERPAID wins by priority | INV-T7 OVERPAID | PASS |
| T8 | Added invoice with blank ID and invoice with missing key | INVALID; remaining records processed | Both INVALID; six baseline invoices processed | PASS |

---

## T1 — Baseline dataset

**Change:** None (baseline six invoices).

**Expected:** Valid/invalid 6/0; OVERDUE 2, PAID 1, UNPAID 1, PARTIALLY_PAID 1, OVERPAID 1; total invoiced 61,000; total received 26,000; total outstanding 37,000; total overpayment 2,000; overdue IDs INV-101, INV-106.

**Observed:**
```text
INV-101: OVERDUE, Total: 12000 MKD, Paid: 4000 MKD, Outstanding: 8000 MKD, Days Overdue: 8
INV-102: PAID, Total: 8000 MKD, Paid: 8000 MKD, Outstanding: 0 MKD, Days Overdue: 0
INV-103: UNPAID, Total: 9000 MKD, Paid: 0 MKD, Outstanding: 9000 MKD, Days Overdue: 0
INV-104: PARTIALLY_PAID, Total: 15000 MKD, Paid: 5000 MKD, Outstanding: 10000 MKD, Days Overdue: 0
INV-105: OVERPAID, Total: 7000 MKD, Paid: 9000 MKD, Outstanding: 0 MKD, Days Overdue: 0
INV-106: OVERDUE, Total: 10000 MKD, Paid: 0 MKD, Outstanding: 10000 MKD, Days Overdue: 15
Status Counts: {'PAID': 1, 'UNPAID': 1, 'OVERPAID': 1, 'PARTIALLY_PAID': 1, 'OVERDUE': 2}
Total Invoiced: 61000 MKD
Total Received: 26000 MKD
Total Outstanding: 37000 MKD
Total Overpayment: 2000 MKD
Overdue Invoice IDs: ['INV-101', 'INV-106']
Invalid records: 0
Valid records: 6
Note: Total outstanding is not equal to invoiced minus received
because overpayments are not applied to other invoices.
```

**Result:** PASS

---

## T2 — Empty invoice list

**Change:** All six baseline records commented out, so `invoices` is an empty list.

**Expected:** Informative message, zero totals, no crash.

**Observed:**
```text
No invoices to process.
Status Counts: {'PAID': 0, 'UNPAID': 0, 'OVERPAID': 0, 'PARTIALLY_PAID': 0, 'OVERDUE': 0}
Total Invoiced: 0 MKD
Total Received: 0 MKD
Total Outstanding: 0 MKD
Total Overpayment: 0 MKD
Overdue Invoice IDs: []
Invalid records: 0
Valid records: 0
```

**Result:** PASS

---

## T3 — Invoice with total = 0

**Change:** Added `{"id": "INV-T3", "total": 0, "paid": 0, "days_overdue": 0}`.

**Expected:** INV-T3 is INVALID and excluded from totals (totals same as T1).

**Observed:**
```text
INV-101: OVERDUE, Total: 12000 MKD, Paid: 4000 MKD, Outstanding: 8000 MKD, Days Overdue: 8
INV-102: PAID, Total: 8000 MKD, Paid: 8000 MKD, Outstanding: 0 MKD, Days Overdue: 0
INV-103: UNPAID, Total: 9000 MKD, Paid: 0 MKD, Outstanding: 9000 MKD, Days Overdue: 0
INV-104: PARTIALLY_PAID, Total: 15000 MKD, Paid: 5000 MKD, Outstanding: 10000 MKD, Days Overdue: 0
INV-105: OVERPAID, Total: 7000 MKD, Paid: 9000 MKD, Outstanding: 0 MKD, Days Overdue: 0
INV-106: OVERDUE, Total: 10000 MKD, Paid: 0 MKD, Outstanding: 10000 MKD, Days Overdue: 15
INV-T3 is INVALID
Status Counts: {'PAID': 1, 'UNPAID': 1, 'OVERPAID': 1, 'PARTIALLY_PAID': 1, 'OVERDUE': 2}
Total Invoiced: 61000 MKD
Total Received: 26000 MKD
Total Outstanding: 37000 MKD
Total Overpayment: 2000 MKD
Overdue Invoice IDs: ['INV-101', 'INV-106']
Invalid records: 1
Valid records: 6
Note: Total outstanding is not equal to invoiced minus received
because overpayments are not applied to other invoices.
```

**Result:** PASS

---

## T4 — Invoice with paid = -50

**Change:** Added `{"id": "INV-T4", "total": 5000, "paid": -50, "days_overdue": 0}`.

**Expected:** INV-T4 is INVALID and excluded from totals (totals same as T1).

**Observed:**
```text
INV-101: OVERDUE, Total: 12000 MKD, Paid: 4000 MKD, Outstanding: 8000 MKD, Days Overdue: 8
INV-102: PAID, Total: 8000 MKD, Paid: 8000 MKD, Outstanding: 0 MKD, Days Overdue: 0
INV-103: UNPAID, Total: 9000 MKD, Paid: 0 MKD, Outstanding: 9000 MKD, Days Overdue: 0
INV-104: PARTIALLY_PAID, Total: 15000 MKD, Paid: 5000 MKD, Outstanding: 10000 MKD, Days Overdue: 0
INV-105: OVERPAID, Total: 7000 MKD, Paid: 9000 MKD, Outstanding: 0 MKD, Days Overdue: 0
INV-106: OVERDUE, Total: 10000 MKD, Paid: 0 MKD, Outstanding: 10000 MKD, Days Overdue: 15
INV-T4 is INVALID
Status Counts: {'PAID': 1, 'UNPAID': 1, 'OVERPAID': 1, 'PARTIALLY_PAID': 1, 'OVERDUE': 2}
Total Invoiced: 61000 MKD
Total Received: 26000 MKD
Total Outstanding: 37000 MKD
Total Overpayment: 2000 MKD
Overdue Invoice IDs: ['INV-101', 'INV-106']
Invalid records: 1
Valid records: 6
Note: Total outstanding is not equal to invoiced minus received
because overpayments are not applied to other invoices.
```

**Result:** PASS

---

## T5 — Fully paid invoice with days_overdue > 0

**Change:** Added `{"id": "INV-T5", "total": 5000, "paid": 5000, "days_overdue": 4}`.

**Expected:** INV-T5 is PAID (PAID has priority over OVERDUE).

**Observed:**
```text
INV-101: OVERDUE, Total: 12000 MKD, Paid: 4000 MKD, Outstanding: 8000 MKD, Days Overdue: 8
INV-102: PAID, Total: 8000 MKD, Paid: 8000 MKD, Outstanding: 0 MKD, Days Overdue: 0
INV-103: UNPAID, Total: 9000 MKD, Paid: 0 MKD, Outstanding: 9000 MKD, Days Overdue: 0
INV-104: PARTIALLY_PAID, Total: 15000 MKD, Paid: 5000 MKD, Outstanding: 10000 MKD, Days Overdue: 0
INV-105: OVERPAID, Total: 7000 MKD, Paid: 9000 MKD, Outstanding: 0 MKD, Days Overdue: 0
INV-106: OVERDUE, Total: 10000 MKD, Paid: 0 MKD, Outstanding: 10000 MKD, Days Overdue: 15
INV-T5: PAID, Total: 5000 MKD, Paid: 5000 MKD, Outstanding: 0 MKD, Days Overdue: 4
Status Counts: {'PAID': 2, 'UNPAID': 1, 'OVERPAID': 1, 'PARTIALLY_PAID': 1, 'OVERDUE': 2}
Total Invoiced: 66000 MKD
Total Received: 31000 MKD
Total Outstanding: 37000 MKD
Total Overpayment: 2000 MKD
Overdue Invoice IDs: ['INV-101', 'INV-106']
Invalid records: 0
Valid records: 7
Note: Total outstanding is not equal to invoiced minus received
because overpayments are not applied to other invoices.
```

**Result:** PASS

---

## T6 — Partly paid overdue invoice

**Change:** Added `{"id": "INV-T6", "total": 5000, "paid": 1000, "days_overdue": 4}` to the baseline list.

**Expected:** INV-T6 is OVERDUE with outstanding 4,000 MKD. OVERDUE count becomes 3, Total Outstanding 41,000 MKD, Overdue IDs `['INV-101', 'INV-106', 'INV-T6']`.

**Observed:**
```text
INV-101: OVERDUE, Total: 12000 MKD, Paid: 4000 MKD, Outstanding: 8000 MKD, Days Overdue: 8
INV-102: PAID, Total: 8000 MKD, Paid: 8000 MKD, Outstanding: 0 MKD, Days Overdue: 0
INV-103: UNPAID, Total: 9000 MKD, Paid: 0 MKD, Outstanding: 9000 MKD, Days Overdue: 0
INV-104: PARTIALLY_PAID, Total: 15000 MKD, Paid: 5000 MKD, Outstanding: 10000 MKD, Days Overdue: 0
INV-105: OVERPAID, Total: 7000 MKD, Paid: 9000 MKD, Outstanding: 0 MKD, Days Overdue: 0
INV-106: OVERDUE, Total: 10000 MKD, Paid: 0 MKD, Outstanding: 10000 MKD, Days Overdue: 15
INV-T6: OVERDUE, Total: 5000 MKD, Paid: 1000 MKD, Outstanding: 4000 MKD, Days Overdue: 4
Status Counts: {'PAID': 1, 'UNPAID': 1, 'OVERPAID': 1, 'PARTIALLY_PAID': 1, 'OVERDUE': 3}
Total Invoiced: 66000 MKD
Total Received: 27000 MKD
Total Outstanding: 41000 MKD
Total Overpayment: 2000 MKD
Overdue Invoice IDs: ['INV-101', 'INV-106', 'INV-T6']
Invalid records: 0
Valid records: 7
Note: Total outstanding is not equal to invoiced minus received 
because overpayments are not applied to other invoices.
```

**Result:** PASS

---

## T7 — Overpaid invoice with days_overdue > 0

**Change:** Added `{"id": "INV-T7", "total": 5000, "paid": 6000, "days_overdue": 4}`.

**Expected:** INV-T7 is OVERPAID (OVERPAID has priority over OVERDUE).

**Observed:**
```text
INV-101: OVERDUE, Total: 12000 MKD, Paid: 4000 MKD, Outstanding: 8000 MKD, Days Overdue: 8
INV-102: PAID, Total: 8000 MKD, Paid: 8000 MKD, Outstanding: 0 MKD, Days Overdue: 0
INV-103: UNPAID, Total: 9000 MKD, Paid: 0 MKD, Outstanding: 9000 MKD, Days Overdue: 0
INV-104: PARTIALLY_PAID, Total: 15000 MKD, Paid: 5000 MKD, Outstanding: 10000 MKD, Days Overdue: 0
INV-105: OVERPAID, Total: 7000 MKD, Paid: 9000 MKD, Outstanding: 0 MKD, Days Overdue: 0
INV-106: OVERDUE, Total: 10000 MKD, Paid: 0 MKD, Outstanding: 10000 MKD, Days Overdue: 15
INV-T7: OVERPAID, Total: 5000 MKD, Paid: 6000 MKD, Outstanding: 0 MKD, Days Overdue: 4
Status Counts: {'PAID': 1, 'UNPAID': 1, 'OVERPAID': 2, 'PARTIALLY_PAID': 1, 'OVERDUE': 2}
Total Invoiced: 66000 MKD
Total Received: 32000 MKD
Total Outstanding: 37000 MKD
Total Overpayment: 3000 MKD
Overdue Invoice IDs: ['INV-101', 'INV-106']
Invalid records: 0
Valid records: 7
Note: Total outstanding is not equal to invoiced minus received
because overpayments are not applied to other invoices.
```

**Result:** PASS

---

## T8 — Blank ID and missing required key

**Change:** Added two records:
`{"id": "", "total": 5000, "paid": 0, "days_overdue": 0}` (blank ID) and
`{"id": "INV-T8", "total": 5000, "days_overdue": 0}` (missing `paid`).

**Expected:** Both INVALID; the remaining records are still processed.

**Observed:**
```text
INV-101: OVERDUE, Total: 12000 MKD, Paid: 4000 MKD, Outstanding: 8000 MKD, Days Overdue: 8
INV-102: PAID, Total: 8000 MKD, Paid: 8000 MKD, Outstanding: 0 MKD, Days Overdue: 0
INV-103: UNPAID, Total: 9000 MKD, Paid: 0 MKD, Outstanding: 9000 MKD, Days Overdue: 0
INV-104: PARTIALLY_PAID, Total: 15000 MKD, Paid: 5000 MKD, Outstanding: 10000 MKD, Days Overdue: 0
INV-105: OVERPAID, Total: 7000 MKD, Paid: 9000 MKD, Outstanding: 0 MKD, Days Overdue: 0
INV-106: OVERDUE, Total: 10000 MKD, Paid: 0 MKD, Outstanding: 10000 MKD, Days Overdue: 15
 is INVALID
INV-T8 is INVALID
Status Counts: {'PAID': 1, 'UNPAID': 1, 'OVERPAID': 1, 'PARTIALLY_PAID': 1, 'OVERDUE': 2}
Total Invoiced: 61000 MKD
Total Received: 26000 MKD
Total Outstanding: 37000 MKD
Total Overpayment: 2000 MKD
Overdue Invoice IDs: ['INV-101', 'INV-106']
Invalid records: 2
Valid records: 6
Note: Total outstanding is not equal to invoiced minus received
because overpayments are not applied to other invoices.
```

**Result:** PASS
