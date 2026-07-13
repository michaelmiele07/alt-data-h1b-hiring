"""
Line chart of AI/ML-specific H-1B filing share over time, for the
companies with the clearest, most validated stories: Pinterest's
structural break (Q4 FY2023 onward) and Meta's rise-and-pullback tied to
its Superintelligence Labs recruiting spree and August 2025 freeze.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

PROCESSED_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"
OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output"

DARK = "#1A1A1A"
GRAY = "#6E6E6E"
RED = "#B02A2A"
BLUE = "#1F4E8C"
GREEN = "#1B7A2E"

COMPANIES = [
    ("PINS", "Pinterest", RED),
    ("META", "Meta", BLUE),
    ("ADBE", "Adobe", GREEN),
]


def main():
    df = pd.read_csv(PROCESSED_DIR / "ai_hiring_signal.csv")

    fig, ax = plt.subplots(figsize=(7.2, 2.15), dpi=200)
    for ticker, label, color in COMPANIES:
        sub = df[df["ticker"] == ticker].sort_values("fiscal_period")
        ax.plot(sub["fiscal_period"], sub["ai_share"] * 100, label=label,
                color=color, linewidth=1.8, marker="o", markersize=2.5)

    ax.set_title("AI/ML job titles as a share of each company's total H-1B filings, by fiscal quarter",
                 fontsize=8, color=DARK, loc="left", pad=18)
    ax.set_ylim(0, 65)
    ax.set_ylabel("% of filings", fontsize=7, color=GRAY)
    ax.tick_params(axis="both", labelsize=6, colors=GRAY)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(GRAY)
    ax.spines["bottom"].set_color(GRAY)
    ax.legend(fontsize=6.5, frameon=False, loc="upper left")

    # annotate the two validated events
    pins = df[df["ticker"] == "PINS"].sort_values("fiscal_period").reset_index(drop=True)
    q4_2023_idx = pins[pins["fiscal_period"] == "2023-Q4"].index
    if len(q4_2023_idx):
        ax.annotate("Ready's AI-first\nstrategy takes hold", xy=(q4_2023_idx[0], pins.loc[q4_2023_idx[0], "ai_share"] * 100),
                    xytext=(q4_2023_idx[0] - 4, 58), fontsize=6, color=RED,
                    arrowprops=dict(arrowstyle="->", color=RED, lw=0.7))

    meta = df[df["ticker"] == "META"].sort_values("fiscal_period").reset_index(drop=True)
    q3_2025_idx = meta[meta["fiscal_period"] == "2025-Q3"].index
    if len(q3_2025_idx):
        ax.annotate("MSL recruiting\nspree peaks, then\nAug'25 hiring freeze", xy=(q3_2025_idx[0], meta.loc[q3_2025_idx[0], "ai_share"] * 100),
                    xytext=(q3_2025_idx[0] - 6, 35), fontsize=6, color=BLUE,
                    arrowprops=dict(arrowstyle="->", color=BLUE, lw=0.7))

    tick_positions = range(0, len(pins), 2)
    ax.set_xticks(list(tick_positions))
    ax.set_xticklabels([pins["fiscal_period"].iloc[i] for i in tick_positions], rotation=30, ha="right", fontsize=5.5)

    fig.tight_layout(pad=0.3)
    out_path = OUTPUT_DIR / "chart_ai_hiring_trend.png"
    fig.savefig(out_path, transparent=True)
    plt.close(fig)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
