"""
Tests AI-hiring share against EARNINGS SURPRISE (actual EPS vs consensus
estimate, % beat/miss) rather than stock price — a more direct test of
the underlying causal claim ("hiring predicts execution") than price,
which also prices in unrelated things (rate expectations, sentiment,
broad market moves — see build_advanced_analysis.py's excess-return
test).

Free source: yfinance's Ticker.earnings_dates, which includes real
consensus EPS estimates and reported actuals with surprise%, per company.
Limited to the companies with the largest AI-filing footprint (top 50 by
volume) to keep the per-ticker API calls manageable — this data isn't
available in the bulk/batch style Close prices are.
"""
from pathlib import Path

import pandas as pd
import yfinance as yf
from scipy import stats

PROCESSED_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"
TOP_N = 50


def fiscal_period_to_quarter_end(fp: str) -> pd.Timestamp:
    fy, q = fp.split("-Q")
    fy, q = int(fy), int(q)
    quarter_end = {1: (fy - 1, 12, 31), 2: (fy, 3, 31), 3: (fy, 6, 30), 4: (fy, 9, 30)}
    y, m, d = quarter_end[q]
    return pd.Timestamp(year=y, month=m, day=d)


def main():
    signal = pd.read_csv(PROCESSED_DIR / "ai_hiring_signal.csv")
    signal["quarter_end"] = signal["fiscal_period"].apply(fiscal_period_to_quarter_end)

    company_totals = signal.groupby("ticker")["total_filings"].sum().sort_values(ascending=False)
    universe = company_totals.head(TOP_N).index.tolist()
    print(f"Testing earnings surprise for top {len(universe)} companies by AI-filing volume")

    rows = []
    for ticker in universe:
        sub = signal[signal["ticker"] == ticker].sort_values("quarter_end").copy()
        try:
            ed = yf.Ticker(ticker).earnings_dates
        except Exception as e:
            print(f"  {ticker}: earnings_dates failed ({e}), skipping")
            continue
        if ed is None or ed.empty:
            print(f"  {ticker}: no earnings_dates data, skipping")
            continue
        ed = ed.dropna(subset=["Surprise(%)"]).copy()
        ed.index = pd.to_datetime(ed.index).tz_localize(None)
        ed = ed.sort_index()

        for _, row in sub.iterrows():
            # find the first earnings report AFTER this quarter's quarter_end
            future = ed[ed.index > row["quarter_end"]]
            if future.empty:
                continue
            next_earn = future.iloc[0]
            rows.append({
                "ticker": ticker,
                "fiscal_period": row["fiscal_period"],
                "ai_share": row["ai_share"],
                "quarter_end": row["quarter_end"],
                "next_earnings_date": future.index[0],
                "surprise_pct": next_earn["Surprise(%)"],
            })

    panel = pd.DataFrame(rows)
    out_path = PROCESSED_DIR / "earnings_surprise_panel.csv"
    panel.to_csv(out_path, index=False)

    print(f"\nUsable observations: {len(panel)}")
    if len(panel) >= 5:
        r, p = stats.pearsonr(panel["ai_share"], panel["surprise_pct"])
        sig = "significant at 5%" if p < 0.05 else ("suggestive (p<0.10)" if p < 0.10 else "NOT significant")
        print(f"Correlation(AI-share, next-quarter EPS surprise %): r={r:.3f}, p={p:.3f}, n={len(panel)} -> {sig}")

    print(f"Saved to {out_path}")


if __name__ == "__main__":
    main()
