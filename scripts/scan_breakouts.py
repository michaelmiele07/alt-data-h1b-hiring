"""
Scans ALL 2,009 matched companies (not just the top 25 by AI-filing
volume, which is what the original analysis focused on) for the sharpest
AI-hiring-share breakouts — companies making a Pinterest-style structural
pivot into AI hiring that wouldn't surface in a volume-ranked list because
they're starting from a low base.

Guardrail: requires at least MIN_FILINGS total filings in BOTH the
pre-breakout and post-breakout quarter, so a single filing can't produce
a meaningless "0% -> 100%" jump — the same kind of small-N noise problem
flagged throughout this project.
"""
from pathlib import Path

import pandas as pd

PROCESSED_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"
MIN_FILINGS = 8


def main():
    signal = pd.read_csv(PROCESSED_DIR / "ai_hiring_signal.csv")
    signal = signal.sort_values(["ticker", "fiscal_period"])

    # already-known top-25-by-volume names, to flag which breakouts are "new"
    known_top25 = set(
        signal.groupby("ticker")["total_filings"].sum().sort_values(ascending=False).head(25).index
    )

    signal["prev_share"] = signal.groupby("ticker")["ai_share"].shift(1)
    signal["prev_total_filings"] = signal.groupby("ticker")["total_filings"].shift(1)
    signal["share_jump"] = signal["ai_share"] - signal["prev_share"]

    eligible = signal[
        (signal["total_filings"] >= MIN_FILINGS) & (signal["prev_total_filings"] >= MIN_FILINGS)
    ].copy()

    # take each ticker's single biggest jump, to avoid one volatile company
    # dominating the list with multiple rows
    biggest_jump_idx = eligible.groupby("ticker")["share_jump"].idxmax()
    breakouts = eligible.loc[biggest_jump_idx].sort_values("share_jump", ascending=False)
    breakouts["already_known_top25"] = breakouts["ticker"].isin(known_top25)

    out_path = PROCESSED_DIR / "ai_hiring_breakouts.csv"
    breakouts.to_csv(out_path, index=False)

    print(f"Screened {signal['ticker'].nunique()} companies, {len(eligible)} eligible quarter-pairs "
          f"(>={MIN_FILINGS} filings before and after)")
    print(f"\nTop 25 sharpest AI-hiring-share breakouts (any company, ranked by single-quarter jump):")
    cols = ["ticker", "canonical_name", "fiscal_period", "prev_share", "ai_share", "share_jump",
            "total_filings", "already_known_top25"]
    print(breakouts[cols].head(25).to_string(index=False))

    new_candidates = breakouts[~breakouts["already_known_top25"]].head(15)
    print(f"\n--- Of those, NOT already in the top-25-by-volume list (genuinely new candidates) ---")
    print(new_candidates[cols].to_string(index=False))

    print(f"\nSaved to {out_path}")


if __name__ == "__main__":
    main()
