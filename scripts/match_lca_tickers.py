"""
Matches LCA employer names to public-company tickers.

Two layers, same approach as the WARN project's match_tickers.py:
1. SEC EDGAR registry (10,408 companies): legal name suffix-stripped to a
   core name, matched wherever an employer name starts with that core
   (case-insensitive). Catches most big filers directly (Microsoft,
   Cognizant, Infosys, Wipro, Accenture, Meta Platforms, Apple, Intel,
   IBM, Qualcomm, JPMorgan, Salesforce, NVIDIA, Goldman Sachs, Cisco...).
2. Curated override list (data/reference/lca_employer_overrides.csv) for
   employers whose LCA filing name diverges from their SEC legal name:
   Amazon ("Amazon.com Services LLC" vs SEC "AMAZON COM INC"), Google
   ("Google LLC" vs SEC "Alphabet Inc."), Walmart ("WAL-MART ASSOCIATES,
   INC." vs SEC "WALMART INC" — different spelling/hyphenation).

Efficiency note: matches are computed once against the ~164K UNIQUE
employer names (after normalizing casing/whitespace), then joined back
onto the full 2.3M-row dataset — matching every row individually against
~10K reference entries would be far slower.
"""
import re
from pathlib import Path

import pandas as pd

PROCESSED_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"
REFERENCE_DIR = Path(__file__).resolve().parent.parent / "data" / "reference"

MIN_CORE_LEN = 5

# Core names manually verified to produce false positives (found by
# spot-checking every short/generic-core match before publishing this
# data — same discipline as the WARN project's exclusion list):
#   People  -> matched "PEOPLE TECH GROUP INC" (unrelated IT staffing firm) — not People Inc (PPLI)
#   Block   -> matched "Blockfish, Inc." (unrelated) — not Block, Inc. (XYZ)
#   Fermi   -> matched "Fermi Research Alliance, LLC" (operates Fermilab, a DOE physics lab)
#              — not Fermi Inc. (FRMI), a data-center/power company
#   Orange  -> matched "Orange Data Cloud LLC" (unrelated) — not the Orange telecom group
#   Fortis  -> matched "Fortisview LLC" (unrelated) — not Fortis Inc. (FTS)
EXCLUDED_CORE_NAMES = {"people", "block", "fermi", "orange", "fortis"}
LEGAL_SUFFIXES = [
    "incorporated", "corporation", "company", "holdings", "holding",
    "worldwide", "international", "industries", "enterprises",
    "inc", "corp", "co", "llc", "llp", "lp", "ltd", "plc", "pc", "sa", "nv",
]
SUFFIX_RE = re.compile(r"[,\.]?\s*(" + "|".join(LEGAL_SUFFIXES) + r")\.?\s*$", re.IGNORECASE)


def derive_core_name(legal_name: str) -> str:
    name = legal_name.strip()
    for _ in range(3):
        new_name = SUFFIX_RE.sub("", name).strip()
        if new_name == name:
            break
        name = new_name
    return name


def build_reference() -> pd.DataFrame:
    sec = pd.read_csv(REFERENCE_DIR / "sec_company_tickers.csv")
    sec["core_name"] = sec["legal_name"].apply(derive_core_name)
    sec = sec[sec["core_name"].str.len() >= MIN_CORE_LEN]
    sec = sec.rename(columns={"legal_name": "canonical_name"})
    sec["match_prefix"] = sec["core_name"]
    sec_rows = sec[["ticker", "canonical_name", "match_prefix"]].copy()
    sec_rows["source"] = "sec_registry"

    overrides = pd.read_csv(REFERENCE_DIR / "lca_employer_overrides.csv")
    overrides["source"] = "curated_override"

    combined = pd.concat([overrides, sec_rows], ignore_index=True)
    # sort so curated overrides are checked before generic SEC matches
    combined["priority"] = (combined["source"] == "curated_override").astype(int)
    return combined


def match_employer(name, ref: pd.DataFrame):
    if not isinstance(name, str):
        return None
    lc = name.strip().lower()
    candidates = ref[ref["match_prefix"].apply(
        lambda p: lc.startswith(p.lower()) and p.lower() not in EXCLUDED_CORE_NAMES
    )]
    if candidates.empty:
        return None
    # prefer curated overrides, then the longest (most specific) match
    best = candidates.sort_values(["priority", "match_prefix"], key=lambda s: s if s.name == "priority" else s.str.len(),
                                   ascending=[False, False]).iloc[0]
    return best["ticker"], best["canonical_name"], best["source"]


def main():
    df = pd.read_csv(PROCESSED_DIR / "lca_certified_normalized.csv", low_memory=False)
    print(f"Loaded {len(df):,} certified rows")

    # normalize employer name casing/whitespace so "Meta Platforms, Inc" and
    # "META PLATFORMS, INC." group together
    df["employer_clean"] = df["EMPLOYER_NAME"].astype(str).str.strip().str.upper().str.replace(r"\s+", " ", regex=True)

    unique_employers = df["employer_clean"].drop_duplicates().reset_index(drop=True)
    print(f"Unique employer names (case-normalized): {len(unique_employers):,}")

    ref = build_reference()
    print("Matching unique employer names against reference (this may take a minute) ...")
    matches = unique_employers.apply(lambda n: match_employer(n, ref))

    match_df = pd.DataFrame({
        "employer_clean": unique_employers,
        "ticker": matches.apply(lambda m: m[0] if m else None),
        "canonical_name": matches.apply(lambda m: m[1] if m else None),
        "match_source": matches.apply(lambda m: m[2] if m else None),
    })

    merged = df.merge(match_df, on="employer_clean", how="left")
    matched = merged.dropna(subset=["ticker"]).copy()

    out_path = PROCESSED_DIR / "lca_matched.csv"
    matched.to_csv(out_path, index=False)

    print(f"\nMatched {len(matched):,} of {len(df):,} rows ({len(matched)/len(df):.1%}) "
          f"to {matched['ticker'].nunique()} public tickers")
    print(f"  via curated override: {(matched['match_source'] == 'curated_override').sum():,}")
    print(f"  via SEC registry: {(matched['match_source'] == 'sec_registry').sum():,}")
    print("\nTop 30 matched tickers by filing count:")
    print(matched.groupby(["ticker", "canonical_name"]).size().sort_values(ascending=False).head(30).to_string())
    print(f"\nSaved to {out_path}")


if __name__ == "__main__":
    main()
