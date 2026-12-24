"""Pandas pipeline: load and validate a raw invoice CSV, then calculate the metrics.

This module only reads the source file. Writing the reports is done in main.py.
"""

import numpy as np
import pandas as pd

TEXT_COLUMNS = ["invoice_id", "customer"]
NUMBER_COLUMNS = ["total_mkd", "paid_mkd", "overdue_days"]
REQUIRED_COLUMNS = TEXT_COLUMNS + NUMBER_COLUMNS
STATUSES = ["PAID", "OVERDUE", "UNPAID"]


def load_raw(path):
    """Read the CSV as text and add source_row, the line number in the file (header = 1)."""
    raw = pd.read_csv(path, dtype="string", keep_default_na=False,
                      skip_blank_lines=False, encoding="utf-8-sig")
    missing = [column for column in REQUIRED_COLUMNS if column not in raw.columns]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")
    raw = raw[REQUIRED_COLUMNS].fillna("")
    raw.insert(0, "source_row", np.arange(2, len(raw) + 2))
    # Blank lines are not records. They are removed after numbering, so line numbers stay right.
    is_blank = raw[REQUIRED_COLUMNS].eq("").all(axis=1)
    return raw.loc[~is_blank].reset_index(drop=True)


def parse_numbers(text):
    """Convert a text column to float; values that are not numbers become NaN."""
    values = pd.to_numeric(text.to_numpy(dtype=object), errors="coerce")
    return pd.Series(values, index=text.index, dtype="float64")


def find_problems(clean):
    """Return {reason: boolean mask} for every rule except duplicates."""
    problems = {f"missing {column}": clean[column].eq("") for column in REQUIRED_COLUMNS}
    numbers = {}
    for column in NUMBER_COLUMNS:
        values = numbers[column] = parse_numbers(clean[column])
        problems[f"invalid {column}"] = clean[column].ne("") & values.isna()
        problems[f"non-integer {column}"] = values.notna() & values.mod(1).ne(0)
        problems[f"negative {column}"] = values.lt(0)
    problems["paid_mkd exceeds total_mkd"] = numbers["paid_mkd"].gt(numbers["total_mkd"])
    return problems


def validate(raw):
    """Split the raw rows into (validated_df, rejected_df). The input is not changed."""
    clean = raw.copy()
    for column in REQUIRED_COLUMNS:
        clean[column] = clean[column].str.strip()

    problems = find_problems(clean)
    is_valid = ~pd.DataFrame(problems).any(axis=1)
    # Keep-first policy: the first valid row with an ID stays, later ones are rejected.
    is_duplicate = pd.Series(False, index=clean.index)
    is_duplicate[is_valid] = clean.loc[is_valid, "invoice_id"].duplicated(keep="first")
    problems["duplicate invoice_id"] = is_duplicate
    is_valid &= ~is_duplicate

    validated = clean.loc[is_valid].reset_index(drop=True)
    for column in NUMBER_COLUMNS:
        validated[column] = parse_numbers(validated[column]).astype("int64")

    # The rejected rows keep their original text, so they can be compared with the source file.
    rejected = raw.loc[~is_valid].copy()
    reasons = [
        "; ".join(reason for reason, mask in problems.items() if mask[i]) for i in rejected.index
    ]
    # An explicit dtype keeps this a text column when no row is rejected.
    rejected["reason"] = pd.Series(reasons, index=rejected.index, dtype="string")
    return validated, rejected.reset_index(drop=True)


def load_and_validate(path):
    """Return (validated_df, rejected_df) for a CSV file."""
    return validate(load_raw(path))


def add_derived_columns(validated):
    """Return a copy with outstanding_mkd and status."""
    df = validated.copy()
    df["outstanding_mkd"] = df["total_mkd"] - df["paid_mkd"]
    df["status"] = np.select(
        [df["outstanding_mkd"].eq(0), df["overdue_days"].gt(0)],
        ["PAID", "OVERDUE"],
        default="UNPAID",
    )
    return df


def summarize_quality(validated, rejected):
    """Count the rows and the rejection reasons."""
    reasons = rejected["reason"].str.split("; ").explode().value_counts()
    return {
        "raw_rows": len(validated) + len(rejected),
        "valid_rows": len(validated),
        "rejected_rows": len(rejected),
        "rejection_reasons": {str(k): int(v) for k, v in sorted(reasons.items())},
    }


def summarize_invoices(validated, top_n=3):
    """Return the portfolio metrics as normal Python values, ready for JSON."""
    df = add_derived_columns(validated)
    balance = df["outstanding_mkd"]
    is_overdue = df["status"].eq("OVERDUE")
    counts = df["status"].value_counts()
    ranked = df.sort_values(["outstanding_mkd", "invoice_id"], ascending=[False, True])
    return {
        "invoice_count": len(df),
        "total_invoiced_mkd": int(df["total_mkd"].sum()),
        "total_paid_mkd": int(df["paid_mkd"].sum()),
        "total_outstanding_mkd": int(balance.sum()),
        "overdue_outstanding_mkd": int(balance[is_overdue].sum()),
        "status_counts": {status: int(counts.get(status, 0)) for status in STATUSES},
        "average_outstanding_mkd": None if df.empty else round(float(balance.mean()), 2),
        "median_outstanding_mkd": None if df.empty else float(balance.median()),
        "overdue_invoice_ids": df.loc[is_overdue, "invoice_id"].tolist(),
        "top_outstanding": ranked.head(top_n)[["invoice_id", "customer", "outstanding_mkd"]]
                                 .to_dict("records"),
    }


def summarize_by_status(validated):
    """TODO (R10): one row per status with invoice_count and outstanding_mkd.

    Sort by outstanding_mkd descending, then status ascending.
    """
    raise NotImplementedError("R10: group by status")


def summarize_by_customer(validated):
    """TODO (R10): one row per customer with invoice_count and outstanding_mkd.

    Sort by outstanding_mkd descending, then customer ascending.
    """
    raise NotImplementedError("R10: group by customer")
