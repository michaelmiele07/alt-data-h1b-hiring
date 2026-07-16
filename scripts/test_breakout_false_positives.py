"""
Permutation-style null test for the breakout screen in scan_breakouts.py.

The screen ranks ~2,000 companies by their single biggest quarter-over-
quarter jump in AI-filing share, which invites a multiple-comparisons
objection: out of that many companies, some large jumps will occur by
chance even if no company ever truly changed its hiring mix. This script
quantifies that.

Null model: each company's AI-hiring mix is CONSTANT over time — every
quarter's AI filing count is a Binomial(total_filings, company's pooled
long-run AI share) draw. Total filing volumes and the eligibility
guardrail (>= MIN_FILINGS in both adjacent quarters) are kept identical
to the real screen. We simulate many null worlds and count how many
companies clear the same share-jump threshold that admitted the real
candidates.
"""
from pathlib import Path

import numpy as np
import pandas as pd

PROCESSED_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"
MIN_FILINGS = 8
JUMP_THRESHOLD = 0.20  # the ~cutoff that admitted the 10 candidates discussed in the doc
N_SIMS = 500
RNG = np.random.default_rng(42)


def main():
    signal = pd.read_csv(PROCESSED_DIR / "ai_hiring_signal.csv")
    signal = signal.sort_values(["ticker", "fiscal_period"]).reset_index(drop=True)

    # pooled long-run AI share per company (the null: this never changes)
    pooled = signal.groupby("ticker").agg(
        total=("total_filings", "sum"), ai=("ai_filings", "sum")
    )
    pooled["p"] = pooled["ai"] / pooled["total"]
    signal["p_null"] = signal["ticker"].map(pooled["p"])

    # eligibility mask identical to scan_breakouts.py
    signal["prev_total_filings"] = signal.groupby("ticker")["total_filings"].shift(1)
    eligible_mask = (
        (signal["total_filings"] >= MIN_FILINGS)
        & (signal["prev_total_filings"] >= MIN_FILINGS)
    )

    # the REAL screen's count at the same threshold, for comparison
    signal["prev_share_real"] = signal.groupby("ticker")["ai_share"].shift(1)
    real_jump = (signal["ai_share"] - signal["prev_share_real"])[eligible_mask]
    real_by_ticker = real_jump.groupby(signal.loc[eligible_mask, "ticker"]).max()
    real_count = int((real_by_ticker >= JUMP_THRESHOLD).sum())

    totals = signal["total_filings"].to_numpy()
    p_null = signal["p_null"].to_numpy()
    tickers = signal["ticker"].to_numpy()
    elig = eligible_mask.to_numpy()

    # positions of "previous quarter" rows (same ticker, one row up)
    prev_same_ticker = np.zeros(len(signal), dtype=bool)
    prev_same_ticker[1:] = tickers[1:] == tickers[:-1]

    counts = []
    for _ in range(N_SIMS):
        sim_ai = RNG.binomial(totals, p_null)
        sim_share = sim_ai / totals
        jump = np.full(len(signal), np.nan)
        jump[1:] = sim_share[1:] - sim_share[:-1]
        jump[~prev_same_ticker] = np.nan
        ok = elig & ~np.isnan(jump)
        df = pd.DataFrame({"ticker": tickers[ok], "jump": jump[ok]})
        max_jump = df.groupby("ticker")["jump"].max()
        counts.append(int((max_jump >= JUMP_THRESHOLD).sum()))

    counts = np.array(counts)
    print(f"Real screen: {real_count} companies with a max eligible share-jump >= {JUMP_THRESHOLD:.0%}")
    print(f"Null model ({N_SIMS} sims, constant hiring mix per company):")
    print(f"  expected by chance: mean {counts.mean():.1f}, sd {counts.std():.1f}, "
          f"5th-95th pct [{np.percentile(counts, 5):.0f}, {np.percentile(counts, 95):.0f}]")
    print(f"  => excess over chance: ~{real_count - counts.mean():.0f} companies")


if __name__ == "__main__":
    main()
