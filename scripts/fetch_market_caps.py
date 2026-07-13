"""
Fetches current market cap for every ticker in the price-correlation
panel, used to segment the correlation test by company size (mega-cap
vs mid/small-cap) — testing whether the pooled null result is masking a
real effect in smaller companies where a hiring-mix pivot is a bigger
relative deal.
"""
import time
from pathlib import Path

import pandas as pd
import yfinance as yf

PROCESSED_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"


def main():
    panel = pd.read_csv(PROCESSED_DIR / "price_correlation_panel.csv")
    tickers = sorted(panel["ticker"].unique())
    print(f"Fetching market cap for {len(tickers)} tickers ...")

    rows = []
    for i, t in enumerate(tickers):
        try:
            info = yf.Ticker(t).info
            cap = info.get("marketCap")
        except Exception as e:
            print(f"  {t}: failed ({e})")
            cap = None
        rows.append({"ticker": t, "market_cap": cap})
        if (i + 1) % 25 == 0:
            print(f"  ... {i + 1}/{len(tickers)}")
        time.sleep(0.05)

    df = pd.DataFrame(rows)
    out_path = PROCESSED_DIR / "market_caps.csv"
    df.to_csv(out_path, index=False)
    print(f"\nFetched {df['market_cap'].notna().sum()} of {len(df)} market caps")
    print(f"Saved to {out_path}")


if __name__ == "__main__":
    main()
