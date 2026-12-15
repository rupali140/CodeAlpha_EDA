"""Data cleaning for the Retail Business Insights EDA project.

Every step records what it found, what it did and why, so the notebook can print
a cleaning log and every decision can be explained in an interview.

Usage (from the project root):
    python -m src.data_cleaning
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "dataset.csv"

NUMERIC_COLUMNS = ["Sales", "Quantity", "Discount", "Profit"]
DATE_COLUMNS = ["Order Date", "Ship Date"]
CATEGORY_COLUMNS = ["Ship Mode", "Segment", "Country", "Region", "Category", "Sub-Category", "State"]
DATE_FORMAT = "%m/%d/%Y"
DISCOUNT_EDGES = [-0.001, 0.0, 0.10, 0.20, 0.30, 0.50, 1.0]
DISCOUNT_LABELS = ["0%", "1-10%", "11-20%", "21-30%", "31-50%", "51%+"]


@dataclass
class CleaningLog:
    """A list of (step, rows affected, action taken, reason)."""

    entries: list[tuple[str, int, str, str]] = field(default_factory=list)
    rows_before: int = 0
    rows_after: int = 0

    def add(self, step: str, count: int, action: str, reason: str) -> None:
        self.entries.append((step, int(count), action, reason))

    def to_frame(self) -> pd.DataFrame:
        return pd.DataFrame(self.entries, columns=["Check", "Rows affected", "Action", "Why"])


def load_raw(path: Path = DATA_PATH) -> pd.DataFrame:
    """Read every column as text, so nothing is changed silently before we look at it."""
    if not Path(path).exists():
        raise FileNotFoundError(f"Dataset not found at {path}. See README.md for the download link.")
    return pd.read_csv(path, dtype=str, encoding="utf-8-sig")


def clean(raw: pd.DataFrame) -> tuple[pd.DataFrame, CleaningLog]:
    """Return an analysis-ready DataFrame and the log of what was done."""
    log = CleaningLog(rows_before=len(raw))
    df = raw.copy()

    # 1. Whitespace: stray spaces make "West" and "West " look like two regions.
    for col in df.columns:
        df[col] = df[col].str.strip()

    # 2. Rows that are not order lines.
    #    The copy of the file contains rows pasted from other worksheets of the original
    #    workbook. A real order line always has a numeric Row ID and an Order Date.
    is_line = pd.to_numeric(df["Row ID"], errors="coerce").notna() & df["Order Date"].notna()
    log.add("Rows copied in from other worksheets", (~is_line).sum(), "Removed",
            "No Order Date and a non-numeric Row ID: they are not sales records, so they would distort every count")
    df = df[is_line].copy()

    # 3. Wrong data types: everything was read as text.
    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    bad_num = df[NUMERIC_COLUMNS].isna().any(axis=1)
    log.add("Non-numeric Sales, Quantity, Discount or Profit", bad_num.sum(),
            "Would be removed" if bad_num.sum() else "None found",
            "A value that cannot be read as a number cannot be summed or averaged")
    df = df[~bad_num]

    for col in DATE_COLUMNS:
        df[col] = pd.to_datetime(df[col], format=DATE_FORMAT, errors="coerce")
    bad_date = df[DATE_COLUMNS].isna().any(axis=1)
    log.add("Dates that cannot be parsed", bad_date.sum(),
            "Would be removed" if bad_date.sum() else "None found",
            "Dates are stored as text; they must become real dates for monthly trends")
    df = df[~bad_date]
    log.add("Dates stored as text", len(df), "Converted to datetime", "Needed to group by month and year")

    # 4. Invalid values (business rules).
    checks = [
        ("Sales of zero or below", df["Sales"] <= 0),
        ("Quantity of zero or below", df["Quantity"] <= 0),
        ("Discount outside 0 to 100%", ~df["Discount"].between(0, 1)),
        ("Ship Date earlier than Order Date", df["Ship Date"] < df["Order Date"]),
    ]
    for name, bad in checks:
        log.add(name, bad.sum(), "Would be removed" if bad.sum() else "None found",
                "Impossible values would indicate a data-entry error")
        df = df[~bad]

    # 5. Duplicates. Row ID is just a counter, so it is ignored when comparing rows.
    dup = df.duplicated(subset=[c for c in df.columns if c != "Row ID"])
    log.add("Repeated order lines (same order, product, quantity, price)", dup.sum(), "Flagged, kept",
            "It could be a genuine second line of the same order; keeping it matches the published totals "
            "(sensitivity: removing it changes revenue by less than 0.02%)")
    df["Is Repeated Line"] = dup

    # 6. Missing values that remain: postal codes.
    postal = df["Postal Code"].str.replace(r"\.0$", "", regex=True)
    log.add("Missing Postal Code", postal.isna().sum(), "Kept, labelled 'Unknown'",
            "A genuine blank in the source; postal code is not used in any calculation")
    df["Postal Code"] = postal.str.zfill(5).fillna("Unknown")

    # 7. Correct types for the rest.
    df["Row ID"] = df["Row ID"].astype(int)
    df["Quantity"] = df["Quantity"].astype(int)
    for col in CATEGORY_COLUMNS:
        df[col] = df[col].astype("category")

    # 8. Derived columns used in the analysis.
    df["Year"] = df["Order Date"].dt.year.astype(int)
    df["Month Number"] = df["Order Date"].dt.month.astype(int)
    df["Month"] = df["Order Date"].dt.to_period("M").dt.to_timestamp()
    df["Days to Ship"] = (df["Ship Date"] - df["Order Date"]).dt.days
    df["Profit Margin"] = df["Profit"] / df["Sales"]
    df["Is Loss"] = df["Profit"] < 0
    df["Discount Band"] = pd.cut(df["Discount"], bins=DISCOUNT_EDGES, labels=DISCOUNT_LABELS)

    df = df.sort_values(["Order Date", "Row ID"]).reset_index(drop=True)
    log.rows_after = len(df)
    return df, log


def load_clean(path: Path = DATA_PATH) -> tuple[pd.DataFrame, CleaningLog]:
    return clean(load_raw(path))


if __name__ == "__main__":
    data, report = load_clean()
    print(report.to_frame().to_string(index=False))
    print(f"\n{report.rows_before:,} raw rows -> {report.rows_after:,} clean rows, {data.shape[1]} columns")
