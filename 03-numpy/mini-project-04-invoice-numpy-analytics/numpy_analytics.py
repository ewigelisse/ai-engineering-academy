"""NumPy reporting layer for the invoice portfolio.

The Invoice objects stay responsible for validation and payments. This module only reads
their public properties, builds fresh arrays and returns JSON-safe Python values.
It never changes an Invoice.
"""

import numpy as np

STATUSES = ("PAID", "OVERDUE", "UNPAID")


def build_arrays(invoices):
    """Return aligned arrays (same order as the invoices) from validated Invoice objects."""
    records = list(invoices)
    arrays = {
        "invoice_ids": np.array([inv.invoice_id for inv in records], dtype=str),
        "customers": np.array([inv.customer for inv in records], dtype=str),
        "total": np.array([inv.total_amount for inv in records], dtype=np.int64),
        "paid": np.array([inv.paid_amount for inv in records], dtype=np.int64),
        "days": np.array([inv.days_overdue for inv in records], dtype=np.int64),
    }
    lengths = {name: arr.shape for name, arr in arrays.items()}
    if len(set(lengths.values())) != 1:
        raise ValueError(f"Arrays are not aligned: {lengths}")
    return arrays


def calculate_balances(total, paid):
    return total - paid


def classify_statuses(balance, days):
    """PAID if balance is 0, else OVERDUE if days > 0, else UNPAID (vectorized)."""
    return np.where(balance == 0, "PAID", np.where(days > 0, "OVERDUE", "UNPAID"))


def overdue_mask(balance, days):
    return (balance > 0) & (days > 0)


def rank_by_outstanding(invoice_ids, balance):
    """Indices sorted by balance descending, ties broken by invoice ID ascending."""
    # np.lexsort uses the LAST key as the primary key.
    return np.lexsort((invoice_ids, -balance))


def empty_summary():
    return {
        "invoice_count": 0,
        "total_invoiced_mkd": 0,
        "total_paid_mkd": 0,
        "total_outstanding_mkd": 0,
        "overdue_outstanding_mkd": 0,
        "status_counts": {status: 0 for status in STATUSES},
        "average_outstanding_mkd": None,
        "median_outstanding_mkd": None,
        "overdue_invoices": [],
        "ranked_invoices": [],
    }


def summarize_portfolio(invoices):
    """Return validated, JSON-safe summary metrics for a list of Invoice objects."""
    records = list(invoices)
    if not records:
        return empty_summary()

    arrays = build_arrays(records)
    ids, customers = arrays["invoice_ids"], arrays["customers"]
    total, paid, days = arrays["total"], arrays["paid"], arrays["days"]

    balance = calculate_balances(total, paid)
    status = classify_statuses(balance, days)
    is_overdue = overdue_mask(balance, days)
    order = rank_by_outstanding(ids, balance)

    # Python loops below only assemble output dictionaries; all math above is vectorized.
    overdue_invoices = [
        {"invoice_id": str(ids[i]), "customer": str(customers[i]),
         "balance_mkd": int(balance[i]), "days_overdue": int(days[i])}
        for i in np.flatnonzero(is_overdue)
    ]
    ranked_invoices = [
        {"rank": rank, "invoice_id": str(ids[i]), "balance_mkd": int(balance[i]),
         "status": str(status[i])}
        for rank, i in enumerate(order, start=1)
    ]

    return {
        "invoice_count": int(ids.size),
        "total_invoiced_mkd": int(total.sum()),
        "total_paid_mkd": int(paid.sum()),
        "total_outstanding_mkd": int(balance.sum()),
        "overdue_outstanding_mkd": int(balance[is_overdue].sum()),
        "status_counts": {s: int(np.count_nonzero(status == s)) for s in STATUSES},
        "average_outstanding_mkd": round(float(balance.mean()), 2),
        "median_outstanding_mkd": float(np.median(balance)),
        "overdue_invoices": overdue_invoices,
        "ranked_invoices": ranked_invoices,
    }
