"""
Tests whether the AI/ML H-1B filing-share signal actually correlates with
subsequent stock returns — the real question behind "can we cross-
reference this with price," rather than inventing a price target from
nothing.

For each company with a meaningful filing base (>=200 total filings over
the sample), pulls real historical daily prices (yfinance/Yahoo Finance),
aligns them to the same fiscal quarters as the LCA data (confirmed via
actual RECEIVED_DATE boundaries: standard US federal FY — Q1=Oct-Dec,
Q2=Jan-Mar, Q3=Apr-Jun, Q4=Jul-Sep), and computes the correlation between
a quarter's AI-filing share (level and quarter-over-quarter change) and
the STOCK RETURN IN THE FOLLOWING QUARTER — i.e. does this quarter's
hiring-mix shift predict next quarter's price move.

Honesty note: with ~20-25 companies x ~16 usable quarters (a few hundred
company-quarter pairs, not thousands), any correlation found here has
real sampling uncertainty — reported with the sample size alongside the
coefficient, not dressed up as a validated trading rule.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf

PROCESSED_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"


def fiscal_period_to_quarter_end(fp: str) -> pd.Timestamp:
    fy, q = fp.split("-Q")
    fy, q = int(fy), int(q)
    # FY Q1 = Oct-Dec of (fy-1); Q2 = Jan-Mar fy; Q3 = Apr-Jun fy; Q4 = Jul-Sep fy
    quarter_end = {1: (fy - 1, 12, 31), 2: (fy, 3, 31), 3: (fy, 6, 30), 4: (fy, 9, 30)}
    y, m, d = quarter_end[q]
    return pd.Timestamp(year=y, month=m, day=d)


def get_price_near(prices: pd.Series, date: pd.Timestamp, max_lookback_days=7):
    window = prices.loc[:date]
    if window.empty:
        return None
    last_date = window.index[-1]
    if (date - last_date).days > max_lookback_days:
        return None
    return window.iloc[-1]


def main():
    signal = pd.read_csv(PROCESSED_DIR / "ai_hiring_signal.csv")

    company_totals = signal.groupby(["ticker", "canonical_name"])["total_filings"].sum().reset_index()
    universe = company_totals[company_totals["total_filings"] >= 200]["ticker"].tolist()
    print(f"Testing {len(universe)} companies with >=200 total filings: {universe}")

    signal["quarter_end"] = signal["fiscal_period"].apply(fiscal_period_to_quarter_end)

    rows = []
    for ticker in universe:
        sub = signal[signal["ticker"] == ticker].sort_values("quarter_end").copy()
        try:
            hist = yf.download(ticker, start="2021-06-01", end="2026-07-13", progress=False, auto_adjust=True)
        except Exception as e:
            print(f"  {ticker}: download failed ({e}), skipping")
            continue
        if hist.empty:
            print(f"  {ticker}: no price data, skipping")
            continue
        close = hist["Close"]
        if isinstance(close, pd.DataFrame):
            close = close.iloc[:, 0]

        sub["price_at_quarter_end"] = sub["quarter_end"].apply(lambda d: get_price_near(close, d))
        rows.append(sub)
        print(f"  {ticker}: priced {sub['price_at_quarter_end'].notna().sum()} of {len(sub)} quarter-ends")

    panel = pd.concat(rows, ignore_index=True)
    panel = panel.sort_values(["ticker", "quarter_end"])

    # forward return: price at NEXT quarter-end vs THIS quarter-end, per ticker
    panel["next_price"] = panel.groupby("ticker")["price_at_quarter_end"].shift(-1)
    panel["forward_return"] = panel["next_price"] / panel["price_at_quarter_end"] - 1
    panel["ai_share_qoq_change"] = panel.groupby("ticker")["ai_share"].diff()

    out_path = PROCESSED_DIR / "price_correlation_panel.csv"
    panel.to_csv(out_path, index=False)

    usable = panel.dropna(subset=["forward_return", "ai_share"])
    print(f"\nUsable company-quarter observations: {len(usable)}")

    corr_level = usable["ai_share"].corr(usable["forward_return"])
    print(f"Correlation(AI-share LEVEL, forward quarterly return): {corr_level:.3f}  (n={len(usable)})")

    usable_change = panel.dropna(subset=["forward_return", "ai_share_qoq_change"])
    corr_change = usable_change["ai_share_qoq_change"].corr(usable_change["forward_return"])
    print(f"Correlation(AI-share QoQ CHANGE, forward quarterly return): {corr_change:.3f}  (n={len(usable_change)})")

    # per-company correlation for the two headline names, for the write-up
    for t in ["PINS", "META", "ADBE"]:
        sub = usable[usable["ticker"] == t]
        if len(sub) >= 5:
            c = sub["ai_share"].corr(sub["forward_return"])
            print(f"  {t} only: corr={c:.3f} (n={len(sub)})")

    print(f"\nSaved panel to {out_path}")


if __name__ == "__main__":
    main()
