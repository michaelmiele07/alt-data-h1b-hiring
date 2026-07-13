"""
Builds the AI/ML-specific H-1B filing signal: for each public-company
ticker, tracks (a) count of AI/ML-titled LCA filings per fiscal quarter,
(b) average annualized wage offered, and (c) AI filings as a SHARE of
that company's total certified filings that quarter — the share metric
matters more than raw count, since raw count is dominated by whichever
company files the most H-1Bs overall (Amazon, Cognizant, etc.), while
the share captures whether a company is shifting its hiring mix toward
AI/ML roles specifically, which is the actual "investment intensity"
signal.

AI/ML relevance is flagged two ways and combined:
  1. JOB_TITLE (free text) contains an AI/ML keyword.
  2. SOC_TITLE (official occupational code) is "Data Scientists" or
     "Computer and Information Research Scientists" — the two BLS
     categories that best capture AI/ML research and applied roles.
"""
from pathlib import Path

import pandas as pd

PROCESSED_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"

AI_KEYWORD_RE = (
    r"machine learning|artificial intelligence|\bai\b|\bml\b|deep learning|"
    r"neural network|\bllm\b|generative ai|computer vision|nlp\b"
)
AI_SOC_TITLES = {"Data Scientists", "Data Scientist", "Data Scientist, Analytics",
                 "Computer and Information Research Scientists",
                 "Computer and Information Research Scientist"}


def main():
    df = pd.read_csv(PROCESSED_DIR / "lca_matched.csv", low_memory=False)
    print(f"Loaded {len(df):,} matched rows across {df['ticker'].nunique()} tickers")

    job_title_flag = df["JOB_TITLE"].astype(str).str.contains(AI_KEYWORD_RE, case=False, na=False, regex=True)
    soc_flag = df["SOC_TITLE"].isin(AI_SOC_TITLES)
    df["is_ai_role"] = job_title_flag | soc_flag

    print(f"AI/ML-flagged rows: {df['is_ai_role'].sum():,} ({df['is_ai_role'].mean():.1%} of matched)")

    # Bug fix: curated-override matches and SEC-registry matches can produce
    # slightly different canonical_name strings for the SAME ticker (e.g.
    # "Meta Platforms Inc." from the override list vs "Meta Platforms, Inc."
    # from the SEC registry) — grouping by canonical_name as well as ticker
    # then silently splits one company into two rows per quarter. Collapse
    # to a single display name per ticker (the most frequently occurring
    # one) before aggregating.
    ticker_display_name = (
        df.groupby("ticker")["canonical_name"]
        .agg(lambda s: s.value_counts().idxmax())
    )
    df["canonical_name"] = df["ticker"].map(ticker_display_name)

    # total filings per ticker/quarter (denominator for the share metric)
    totals = df.groupby(["ticker", "fiscal_period"]).size().rename("total_filings")

    # AI-specific filings per ticker/quarter
    ai_df = df[df["is_ai_role"]]
    ai_agg = ai_df.groupby(["ticker", "fiscal_period"]).agg(
        ai_filings=("JOB_TITLE", "size"),
        avg_annual_wage=("annual_wage", "mean"),
    )

    combined = totals.to_frame().join(ai_agg, how="left").reset_index()
    combined["canonical_name"] = combined["ticker"].map(ticker_display_name)
    combined["ai_filings"] = combined["ai_filings"].fillna(0).astype(int)
    combined["ai_share"] = combined["ai_filings"] / combined["total_filings"]

    out_path = PROCESSED_DIR / "ai_hiring_signal.csv"
    combined.to_csv(out_path, index=False)

    # rank companies by total AI filings over the full period, restricted to
    # companies with a meaningful overall filing base (avoid tiny-N noise)
    company_totals = combined.groupby(["ticker", "canonical_name"]).agg(
        total_ai_filings=("ai_filings", "sum"),
        total_filings=("total_filings", "sum"),
        avg_ai_share=("ai_share", "mean"),
    ).reset_index()
    company_totals = company_totals[company_totals["total_filings"] >= 200]
    company_totals = company_totals.sort_values("total_ai_filings", ascending=False)

    print(f"\nTop 25 companies by total AI/ML-specific LCA filings (min 200 total filings):")
    print(company_totals.head(25).to_string(index=False))

    print(f"\nSaved to {out_path}")


if __name__ == "__main__":
    main()
