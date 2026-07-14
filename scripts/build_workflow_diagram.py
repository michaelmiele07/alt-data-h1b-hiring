"""
Compact horizontal workflow diagram for the Methodology section.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output"

DARK = "#0b0b0b"
GRAY = "#52514e"
BOX_FILL = "#fcfcfb"
BOX_BORDER = "#c3c2b7"
ACCENT = "#2a78d6"

STEPS = [
    ("RAW SOURCES", "DOL OFLC quarterly LCA\ndisclosure files\n(17 quarters, FY22-FY26)"),
    ("FETCH", "Python requests\n(no browser-UA spoofing\n— that's what triggered\nthe Akamai block)"),
    ("NORMALIZE", "2.5M rows → 2.3M\ncertified; case-\nnormalize employer names"),
    ("MATCH", "SEC EDGAR registry +\ncurated overrides →\n2,009 public tickers"),
    ("SIGNAL", "Flag AI/ML job titles;\ncompute filing count +\nshare-of-mix by quarter"),
    ("OUTPUT", "Case study:\ntrend chart +\nrecommendation"),
]


def main():
    fig, ax = plt.subplots(figsize=(7.4, 1.15), dpi=200)
    ax.set_xlim(0, len(STEPS))
    ax.set_ylim(0, 1)
    ax.axis("off")

    box_w, box_h = 0.86, 0.68
    for i, (title, detail) in enumerate(STEPS):
        cx = i + 0.5
        box = FancyBboxPatch(
            (cx - box_w / 2, 0.5 - box_h / 2), box_w, box_h,
            boxstyle="round,pad=0.02,rounding_size=0.03",
            linewidth=1.1, edgecolor=ACCENT if title in ("SIGNAL", "OUTPUT") else BOX_BORDER,
            facecolor=BOX_FILL,
        )
        ax.add_patch(box)
        ax.text(cx, 0.5 + box_h / 2 - 0.08, title, ha="center", va="top",
                fontsize=6.6, fontweight="bold", color=DARK)
        ax.text(cx, 0.5 - 0.03, detail, ha="center", va="center",
                fontsize=4.9, color=GRAY, linespacing=1.35)
        if i < len(STEPS) - 1:
            ax.annotate("", xy=(cx + box_w / 2 + 0.11, 0.5), xytext=(cx + box_w / 2 + 0.01, 0.5),
                        arrowprops=dict(arrowstyle="-|>", color=DARK, lw=1.1))

    fig.tight_layout(pad=0.15)
    out_path = OUTPUT_DIR / "chart_workflow_diagram.png"
    fig.savefig(out_path, transparent=True)
    plt.close(fig)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
