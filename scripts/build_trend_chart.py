"""
Line chart of AI/ML-specific H-1B filing share over time, for the
companies with the clearest, most validated stories: Pinterest's
structural break (Q4 FY2023 onward) and Meta's rise-and-pullback tied to
its Superintelligence Labs recruiting spree and August 2025 freeze.

Colors follow the validated categorical palette (dataviz skill,
references/palette.md) — fixed hue assignment, not chosen for
"good/bad" connotation. Annotation text uses neutral ink (never the
series color) with a thin leader line in the series color for connection,
per the skill's mark specs.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

PROCESSED_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"
OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output"

# Validated palette (light mode) — dataviz skill references/palette.md
INK_PRIMARY = "#0b0b0b"
INK_SECONDARY = "#52514e"
INK_MUTED = "#898781"
GRIDLINE = "#e1e0d9"
AXIS = "#c3c2b7"

SLOT_RED = "#e34948"      # categorical slot 6
SLOT_BLUE = "#2a78d6"     # categorical slot 1
SLOT_GREEN = "#008300"    # categorical slot 4

COMPANIES = [
    ("PINS", "Pinterest", SLOT_RED),
    ("META", "Meta", SLOT_BLUE),
    ("ADBE", "Adobe", SLOT_GREEN),
]


def main():
    df = pd.read_csv(PROCESSED_DIR / "ai_hiring_signal.csv")

    fig, ax = plt.subplots(figsize=(7.2, 2.15), dpi=200)
    ax.set_axisbelow(True)
    ax.yaxis.grid(True, color=GRIDLINE, linewidth=0.7, zorder=0)

    for ticker, label, color in COMPANIES:
        sub = df[df["ticker"] == ticker].sort_values("fiscal_period")
        ax.plot(sub["fiscal_period"], sub["ai_share"] * 100, label=label,
                color=color, linewidth=2.0, marker="o", markersize=3.2,
                markeredgecolor="white", markeredgewidth=0.4, zorder=3)

    ax.set_title("AI/ML job titles as a share of each company's total H-1B filings, by fiscal quarter",
                 fontsize=8, color=INK_PRIMARY, loc="left", pad=18, fontweight="medium")
    ax.set_ylim(0, 65)
    ax.set_ylabel("% of filings", fontsize=7, color=INK_SECONDARY)
    ax.tick_params(axis="both", labelsize=6, colors=INK_MUTED)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)
    ax.spines["bottom"].set_linewidth(0.8)
    legend = ax.legend(fontsize=6.5, frameon=False, loc="upper left")
    for text in legend.get_texts():
        text.set_color(INK_SECONDARY)

    # annotate the two validated events — neutral ink text, colored leader line
    pins = df[df["ticker"] == "PINS"].sort_values("fiscal_period").reset_index(drop=True)
    q4_2023_idx = pins[pins["fiscal_period"] == "2023-Q4"].index
    if len(q4_2023_idx):
        ax.annotate("Ready's AI-first\nstrategy takes hold", xy=(q4_2023_idx[0], pins.loc[q4_2023_idx[0], "ai_share"] * 100),
                    xytext=(q4_2023_idx[0] - 4, 58), fontsize=6, color=INK_SECONDARY,
                    arrowprops=dict(arrowstyle="->", color=SLOT_RED, lw=0.9))

    meta = df[df["ticker"] == "META"].sort_values("fiscal_period").reset_index(drop=True)
    q3_2025_idx = meta[meta["fiscal_period"] == "2025-Q3"].index
    if len(q3_2025_idx):
        ax.annotate("MSL recruiting\nspree peaks, then\nAug'25 hiring freeze", xy=(q3_2025_idx[0], meta.loc[q3_2025_idx[0], "ai_share"] * 100),
                    xytext=(q3_2025_idx[0] - 6, 35), fontsize=6, color=INK_SECONDARY,
                    arrowprops=dict(arrowstyle="->", color=SLOT_BLUE, lw=0.9))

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
