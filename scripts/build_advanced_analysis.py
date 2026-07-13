"""
Extends the price-correlation test four ways, per explicit request to dig
deeper rather than accept the flat 0.05 pooled correlation at face value:

1. EXCESS RETURNS: subtract the SPY return over the same window before
   correlating — the original test used raw returns, which are swamped by
   market-wide moves having nothing to do with any one company's hiring.
2. MARKET-CAP SEGMENTATION: split the panel into size tiers. A hiring-mix
   pivot is a much bigger relative deal for a $20B company than a $2T one
   — pooling them together could hide a real small/mid-cap effect.
3. WAGE GROWTH: test AI-role wage growth (not just filing share) as an
   alternate signal — rising pay for AI roles specifically is a purer
   "how hard is this company fighting for AI talent" read.
4. STATISTICAL SIGNIFICANCE: every correlation gets a p-value (scipy
   Pearson test), not just a bare coefficient — "0.05, p=0.87" is a much
   more honest statement than "0.05" alone.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf
from scipy import stats

PROCESSED_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"

MARKET_CAP_TIERS = [
    (0, 10e9, "Small/Mid (<$10B)"),
    (10e9, 200e9, "Large ($10B-$200B)"),
    (200e9, np.inf, "Mega (>$200B)"),
]


def fiscal_period_to_quarter_end(fp: str) -> pd.Timestamp:
    fy, q = fp.split("-Q")
    fy, q = int(fy), int(q)
    quarter_end = {1: (fy - 1, 12, 31), 2: (fy, 3, 31), 3: (fy, 6, 30), 4: (fy, 9, 30)}
    y, m, d = quarter_end[q]
    return pd.Timestamp(year=y, month=m, day=d)


def get_price_near(prices, date, max_lookback_days=7):
    window = prices.loc[:date]
    if window.empty:
        return None
    last_date = window.index[-1]
    if (date - last_date).days > max_lookback_days:
        return None
    return window.iloc[-1]


def report_corr(x, y, label):
    mask = x.notna() & y.notna()
    x, y = x[mask], y[mask]
    if len(x) < 5:
        print(f"  {label}: insufficient data (n={len(x)})")
        return None
    r, p = stats.pearsonr(x, y)
    sig = "significant at 5%" if p < 0.05 else ("suggestive (p<0.10)" if p < 0.10 else "NOT significant")
    print(f"  {label}: r={r:.3f}, p={p:.3f}, n={len(x)} -> {sig}")
    return {"label": label, "r": r, "p": p, "n": len(x)}


def main():
    panel = pd.read_csv(PROCESSED_DIR / "price_correlation_panel.csv")
    panel["quarter_end"] = pd.to_datetime(panel["quarter_end"])

    # ---- 1. EXCESS RETURNS ----
    print("Fetching SPY benchmark ...")
    spy = yf.download("SPY", start="2021-06-01", end="2026-07-13", progress=False, auto_adjust=True)
    spy_close = spy["Close"]
    if isinstance(spy_close, pd.DataFrame):
        spy_close = spy_close.iloc[:, 0]

    quarter_ends = sorted(panel["quarter_end"].unique())
    spy_at_qend = {qe: get_price_near(spy_close, pd.Timestamp(qe)) for qe in quarter_ends}
    panel["spy_price"] = panel["quarter_end"].map(spy_at_qend)
    panel["spy_next_price"] = panel["ticker"].map(lambda t: None)  # placeholder, filled below per-row
    spy_series = panel[["quarter_end", "spy_price"]].drop_duplicates().sort_values("quarter_end")
    spy_series["spy_next_price"] = spy_series["spy_price"].shift(-1)
    spy_series["spy_forward_return"] = spy_series["spy_next_price"] / spy_series["spy_price"] - 1
    panel = panel.drop(columns=["spy_next_price"]).merge(
        spy_series[["quarter_end", "spy_forward_return"]], on="quarter_end", how="left"
    )
    panel["excess_forward_return"] = panel["forward_return"] - panel["spy_forward_return"]

    print("\n=== 1. EXCESS RETURNS (market-adjusted) ===")
    results = []
    results.append(report_corr(panel["ai_share"], panel["forward_return"], "AI-share level vs RAW forward return"))
    results.append(report_corr(panel["ai_share"], panel["excess_forward_return"], "AI-share level vs EXCESS (SPY-adjusted) forward return"))
    results.append(report_corr(panel["ai_share_qoq_change"], panel["excess_forward_return"], "AI-share QoQ change vs EXCESS forward return"))

    # ---- 2. MARKET-CAP SEGMENTATION ----
    print("\n=== 2. SEGMENTED BY MARKET CAP (using excess returns) ===")
    caps = pd.read_csv(PROCESSED_DIR / "market_caps.csv")
    panel = panel.merge(caps, on="ticker", how="left")

    def tier_label(cap):
        if pd.isna(cap):
            return None
        for lo, hi, label in MARKET_CAP_TIERS:
            if lo <= cap < hi:
                return label
        return None

    panel["cap_tier"] = panel["market_cap"].apply(tier_label)
    for _, _, label in MARKET_CAP_TIERS:
        sub = panel[panel["cap_tier"] == label]
        report_corr(sub["ai_share"], sub["excess_forward_return"], f"{label}")

    # ---- 3. WAGE GROWTH AS A SIGNAL ----
    print("\n=== 3. WAGE GROWTH (not just filing share/count) ===")
    panel["wage_qoq_change"] = panel.groupby("ticker")["avg_annual_wage"].pct_change()
    report_corr(panel["wage_qoq_change"], panel["excess_forward_return"], "AI-role wage QoQ change vs EXCESS forward return")

    out_path = PROCESSED_DIR / "advanced_analysis_panel.csv"
    panel.to_csv(out_path, index=False)
    print(f"\nSaved extended panel to {out_path}")

    return results


if __name__ == "__main__":
    main()
