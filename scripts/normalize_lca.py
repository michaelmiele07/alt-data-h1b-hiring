"""
Unifies the 17 quarterly LCA disclosure files into one normalized schema,
filtered to CERTIFIED cases only (denied/withdrawn applications aren't a
real hiring signal).

Only pulls the columns actually needed (these files have ~96-98 columns
each and run up to 140MB/quarter, so trimming columns at read-time via
`usecols` meaningfully speeds this up).
"""
import re
from pathlib import Path

import pandas as pd

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
PROCESSED_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"

NEEDED_COLS = [
    "CASE_STATUS", "RECEIVED_DATE", "DECISION_DATE", "JOB_TITLE", "SOC_TITLE",
    "EMPLOYER_NAME", "WORKSITE_STATE", "TOTAL_WORKER_POSITIONS",
    "WAGE_RATE_OF_PAY_FROM", "WAGE_RATE_OF_PAY_TO", "WAGE_UNIT_OF_PAY",
]

FY_Q_RE = re.compile(r"lca_FY(\d{4})_Q(\d)\.xlsx")


def annualize_wage(row):
    """Converts wage to an annualized figure regardless of the pay unit."""
    multiplier = {
        "Year": 1, "Month": 12, "Bi-Weekly": 26, "Week": 52, "Hour": 2080,
    }.get(row["WAGE_UNIT_OF_PAY"])
    if multiplier is None or pd.isna(row["WAGE_RATE_OF_PAY_FROM"]):
        return None
    return row["WAGE_RATE_OF_PAY_FROM"] * multiplier


def main():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    files = sorted(RAW_DIR.glob("lca_FY*.xlsx"))
    print(f"Found {len(files)} quarterly files to normalize")

    frames = []
    for path in files:
        m = FY_Q_RE.match(path.name)
        fy, q = int(m.group(1)), int(m.group(2))
        print(f"  Reading {path.name} ...")
        df = pd.read_excel(path, usecols=lambda c: c in NEEDED_COLS)
        df["fiscal_year"] = fy
        df["fiscal_quarter"] = q
        frames.append(df)
        print(f"    {len(df):,} rows")

    combined = pd.concat(frames, ignore_index=True)
    print(f"\nTotal rows across all quarters: {len(combined):,}")

    certified = combined[combined["CASE_STATUS"] == "Certified"].copy()
    print(f"Certified rows: {len(certified):,} ({len(certified)/len(combined):.1%})")

    certified["annual_wage"] = certified.apply(annualize_wage, axis=1)
    certified["RECEIVED_DATE"] = pd.to_datetime(certified["RECEIVED_DATE"], errors="coerce")
    certified["fiscal_period"] = certified["fiscal_year"].astype(str) + "-Q" + certified["fiscal_quarter"].astype(str)

    out_path = PROCESSED_DIR / "lca_certified_normalized.csv"
    certified.to_csv(out_path, index=False)

    print(f"\nDate range: {certified['RECEIVED_DATE'].min().date()} to {certified['RECEIVED_DATE'].max().date()}")
    print(f"Unique employers: {certified['EMPLOYER_NAME'].nunique():,}")
    print(f"Saved to {out_path}")


if __name__ == "__main__":
    main()
