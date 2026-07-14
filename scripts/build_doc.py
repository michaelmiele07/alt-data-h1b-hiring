"""
Builds the H-1B/LCA AI-hiring case study, structured as:
Business Problem -> Alt Data Source -> Methodology/Models (workflow
diagram) -> Actionable Insights (trend chart + robustness-check table) ->
Business Impact -> Investment Recommendation.

Visual system follows the dataviz skill's validated palette
(references/palette.md): fixed categorical hues, status colors reserved
for state (never series identity), text stays in ink tokens.
"""
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output"

# ---- validated palette tokens (dataviz skill, light mode) ----
INK_PRIMARY = RGBColor(0x0B, 0x0B, 0x0B)
INK_SECONDARY = RGBColor(0x52, 0x51, 0x4E)
INK_MUTED = RGBColor(0x89, 0x87, 0x81)
SURFACE = "fcfcfb"
PAGE_PLANE = "f9f9f7"
GRIDLINE = "e1e0d9"
HEADER_SHADE = "2F2F2F"  # near-ink, for table header rows (kept dark for contrast w/ white text)

# status palette (reserved for state, never series identity)
STATUS_GOOD = RGBColor(0x0C, 0xA3, 0x0C)
STATUS_WARNING = RGBColor(0xB8, 0x7A, 0x00)  # darkened for text-legibility vs the raw #fab219
STATUS_MUTED = RGBColor(0x89, 0x87, 0x81)
TINT_GOOD = "E3F4E3"
TINT_WARNING = "FDF0DA"
TINT_NEUTRAL = "F2F2F0"

# categorical (chart) hues, referenced here only for the legend-key text in prose
SLOT_RED = "e34948"
SLOT_BLUE = "2a78d6"
SLOT_GREEN = "008300"

# Real, current, sourced (Yahoo Finance analyst-consensus aggregation) —
# NOT derived from the H-1B signal. Captured 2026-07-13.
PRICE_DATA = {
    "PINS": {"price": 22.60, "target": 27.78, "analysts": 35, "rec": "Buy"},
    "META": {"price": 656.73, "target": 828.34, "analysts": 58, "rec": "Strong Buy"},
    "ADBE": {"price": 230.61, "target": 272.48, "analysts": 33, "rec": "Hold"},
    "FDX": {"price": 313.74, "target": 350.99, "analysts": 24, "rec": "Buy"},
}


def add_run(paragraph, text, bold=False, italic=False, size=8.0, color=None, font="Calibri"):
    run = paragraph.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    run.font.name = font
    if color:
        run.font.color.rgb = color
    return run


def section_heading(doc, text, size=9.5, space_before=4, space_after=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 0.95
    add_run(p, text, bold=True, size=size, color=INK_PRIMARY)
    return p


def body_paragraph(doc, text, size=8.0, space_after=2, color=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 0.95
    add_run(p, text, size=size, color=color)
    return p


def bullet(doc, label, text, size=7.8):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(1.5)
    p.paragraph_format.line_spacing = 0.95
    p.paragraph_format.left_indent = Inches(0.15)
    add_run(p, "•  ", bold=True, size=size)
    add_run(p, f"{label}: ", bold=True, size=size)
    add_run(p, text, size=size)


def add_centered_picture(doc, path, width):
    p = doc.add_paragraph()
    p.alignment = 1
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(path), width=width)


def shade_cell(cell, hex_color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def bordered_box(doc, text_lines, fill_hex=SURFACE, border_hex="c3c2b7"):
    """A callout box (executive summary) — shaded surface, hairline border, no header row."""
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.rows[0].cells[0]
    cell.width = Inches(7.7)
    shade_cell(cell, fill_hex)
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:color"), border_hex)
        borders.append(el)
    tc_pr.append(borders)
    tc_mar = OxmlElement("w:tcMar")
    for tag, val in (("top", 80), ("bottom", 80), ("left", 120), ("right", 120)):
        node = OxmlElement(f"w:{tag}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)
    tc_pr.append(tc_mar)

    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(1)
    add_run(p, "EXECUTIVE SUMMARY  ", bold=True, size=7.6, color=INK_PRIMARY)
    add_run(p, text_lines[0], size=7.6, color=INK_SECONDARY)
    for line in text_lines[1:]:
        p2 = cell.add_paragraph()
        p2.paragraph_format.space_after = Pt(0)
        add_run(p2, line, size=7.6, color=INK_SECONDARY)
    return table


def stats_table(doc, headers, rows, col_widths):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    table.autofit = False
    for i, cell in enumerate(table.rows[0].cells):
        cell.width = Inches(col_widths[i])
        shade_cell(cell, HEADER_SHADE)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        add_run(p, headers[i], bold=True, size=6.8, color=RGBColor(0xFF, 0xFF, 0xFF))
    for r, row_data in enumerate(rows, start=1):
        shade = "FFFFFF" if r % 2 else TINT_NEUTRAL
        for c, value in enumerate(row_data):
            cell = table.rows[r].cells[c]
            cell.width = Inches(col_widths[c])
            shade_cell(cell, shade)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 0.95
            add_run(p, value, size=6.6, bold=(c == 0), color=INK_SECONDARY if c else INK_PRIMARY)
    return table


def build():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(0.14)
    section.bottom_margin = Inches(0.14)
    section.left_margin = Inches(0.4)
    section.right_margin = Inches(0.4)

    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(8.0)

    title = doc.add_paragraph()
    title.paragraph_format.space_after = Pt(1)
    add_run(title, "H-1B FILING MIX AS AN AI-HIRING-INVESTMENT SIGNAL",
            bold=True, size=13, color=INK_PRIMARY)

    byline = doc.add_paragraph()
    byline.paragraph_format.space_after = Pt(5)
    add_run(byline,
            "Alternative Data Case Study  |  DOL OFLC H-1B/LCA Disclosure Data  |  "
            "[Your Name] • [email] • [phone]",
            italic=True, size=8.2, color=INK_MUTED)

    # Executive summary callout
    bordered_box(doc, [
        "Tested whether a company's H-1B filing mix — specifically, the share going to AI/ML job titles — "
        "predicts stock returns. Across 6 independent tests (raw and excess returns, market-cap segments, "
        "wage growth, earnings surprise), the answer is consistently no.",
        "What the data IS good for: catching genuine corporate AI-hiring pivots before they're discussed on "
        "an earnings call. Three validated cases inside (Pinterest, Meta, FedEx), each checked against real "
        "primary sources, including where the story does NOT fully explain the timing.",
    ])

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(3)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "1A1A1A")
    pBdr.append(bottom)
    pPr.append(pBdr)

    # 1. BUSINESS PROBLEM
    section_heading(doc, "1. BUSINESS PROBLEM")
    body_paragraph(doc,
        "Can a company's H-1B visa sponsorship mix — specifically, what share of its filings are for AI/ML "
        "job titles, and how that share moves over time — serve as a leading indicator of where a company is "
        "actually redirecting its hiring investment, ahead of (or alongside) its own public AI narrative? "
        "This uses free, official Dept. of Labor disclosure data that nobody currently mines for filing-"
        "velocity or mix-shift signals — most existing tools built on this data are static lookup/search "
        "sites, not longitudinal analysis.", size=7.6)

    # 2. ALT DATA SOURCE
    section_heading(doc, "2. ALT DATA SOURCE")
    bullet(doc, "DOL OFLC LCA Disclosure Data", "quarterly Excel files covering every certified H-1B/H-1B1/E-3 "
           "labor certification — employer name, job title, wage, worksite, case status, filing date. Free, "
           "public, no key required. Pulled 17 quarters (FY2022–FY2026 Q1), 2.5M raw rows.")
    bullet(doc, "Access note", "dol.gov's file host blocks requests carrying a spoofed browser User-Agent "
           "(confirmed via repeated testing — every Chrome-style header was rejected by Akamai's bot "
           "protection) but allows plain, undisguised requests through without issue. Counterintuitive, but "
           "reproducible: this fetcher deliberately sends no custom User-Agent at all.")
    bullet(doc, "SEC EDGAR company registry", "free, 10,408 public companies, used to match LCA employer "
           "names to tickers (reused the same suffix-stripping approach from a prior WARN-notice project).")

    # 3. METHODOLOGY / MODELS
    section_heading(doc, "3. METHODOLOGY / MODELS", space_before=3)
    add_centered_picture(doc, OUTPUT_DIR / "chart_workflow_diagram.png", Inches(7.3))
    body_paragraph(doc,
        "Filtered to CERTIFIED cases only (91.8% of raw filings). Matched employers to 2,009 tickers via SEC "
        "EDGAR + a small curated override list for name mismatches (e.g. “Amazon.com Services LLC” vs SEC's "
        "“Amazon Com Inc”); spot-checked and excluded 5 confirmed false-positive matches (short/generic core "
        "names like “Fermi” colliding with unrelated companies — same failure mode as a prior WARN-notice "
        "project). AI/ML relevance flagged via job-title keywords (machine learning, AI, deep learning, etc.) "
        "OR official SOC occupational codes (Data Scientists; Computer and Information Research Scientists). "
        "Signal = AI-flagged filings as a SHARE of each company's total filings per quarter — share matters "
        "more than raw count, which is dominated by whoever files the most H-1Bs overall (Amazon, Cognizant).",
        size=7.4)

    # 4. ACTIONABLE INSIGHTS
    section_heading(doc, "4. ACTIONABLE INSIGHTS", space_before=3)
    add_centered_picture(doc, OUTPUT_DIR / "chart_ai_hiring_trend.png", Inches(6.8))
    body_paragraph(doc,
        "Pinterest is the standout, non-obvious finding: its AI-filing share jumped from ~5-10% through 2023 "
        "to a sustained 36-54% starting Q4 FY2023 and never fell back — the most dramatic, durable shift of "
        "any company checked. Verified against earnings materials: this aligns with CEO Bill Ready's AI-first "
        "strategy and the Oct 2024 “Performance+” AI ad suite launch, and January 2026 layoffs explicitly "
        "reallocating headcount toward AI — but no single Q4 2023 catalyst explains the exact timing of the "
        "initial break, an honest gap rather than a forced narrative. Meta is the cleaner confirming case: "
        "share rose steadily to a 23.4% peak in Q3 FY2025, matching a well-documented, publicized AI recruiting "
        "spree for “Meta Superintelligence Labs,” then fell back exactly when Meta's August 2025 hiring freeze "
        "was reported. Adobe shows a noisier, less directional pattern — a useful contrast case. Beyond the "
        "top 25 filers by volume, scanning all 2,009 matched companies for the sharpest breakouts surfaced "
        "FedEx — AI-share jumped from 7.3% to 44.2% in fiscal Q4 2024 on a base of 52 filings. Real, dated "
        "catalysts coincide (FedEx Surround AI platform, Aug 20 2024; the Nimble AI-robotics alliance, "
        "Sept 5 2024) but no FedEx statement directly ties the mix shift to them — plausible, not confirmed.",
        size=7.3)

    tbl_head = doc.add_paragraph()
    tbl_head.paragraph_format.space_before = Pt(3)
    tbl_head.paragraph_format.space_after = Pt(2)
    add_run(tbl_head, "DOES THIS PREDICT PRICE? SIX INDEPENDENT TESTS", bold=True, size=7.6, color=INK_PRIMARY)

    stats_rows = [
        ("Raw stock return (pooled, n=3,979)", "0.050", "0.002", "Looked significant — but see next row"),
        ("Excess return vs. S&P 500 (same panel)", "0.006", "0.688", "Not significant — prior row was market beta"),
        ("Excess return, Small/Mid-cap tier", "-0.039", "0.211", "Not significant"),
        ("Excess return, Large-cap tier", "0.031", "0.133", "Not significant"),
        ("Excess return, Mega-cap tier", "0.062", "0.154", "Not significant"),
        ("AI-role wage growth vs. excess return", "0.006", "0.764", "Not significant"),
        ("Earnings surprise %, next quarter (n=838)", "-0.003", "0.942", "Not significant"),
    ]
    stats_table(doc, ["Test", "r", "p-value", "Verdict"], stats_rows, [3.3, 0.6, 0.7, 2.7])
    body_paragraph(doc,
        "Every refinement — market adjustment, size segmentation, a second signal, a different outcome "
        "variable — returns the same answer: no demonstrated quantitative relationship. The one “significant” "
        "number in the table is a confound, reported here because it would have been the wrong headline.",
        size=7.3, space_after=3)

    # 5. BUSINESS IMPACT
    section_heading(doc, "5. BUSINESS IMPACT", space_before=3)
    body_paragraph(doc,
        "This is a mix-shift monitor, not a scored backtest: it flags which companies are genuinely "
        "redirecting hiring investment toward AI/ML (Pinterest, Meta) versus which show noisy, non-"
        "directional patterns (Adobe) — and, because it updates quarterly from a public filing, it can catch "
        "a mix shift (or reversal, like Meta's August 2025 freeze) before it's explicitly discussed on an "
        "earnings call.", size=7.6)

    # 6. INVESTMENT RECOMMENDATION
    section_heading(doc, "6. INVESTMENT RECOMMENDATION", space_before=3)
    body_paragraph(doc,
        "This signal has NOT been shown to predict returns (Section 4) — the calls below are strategy-"
        "confirmation reads, not price targets derived from this data. Price/consensus figures are real and "
        "current, sourced from analyst-consensus aggregation (Yahoo Finance), not calculated from the H-1B "
        "signal.", size=7.6)

    col_widths = [0.65, 0.75, 1.15, 1.15, 1.55, 2.05]
    headers = ["Ticker", "Price", "Consensus Tgt", "Analyst View", "Signal Read", "Entry / Exit Trigger"]
    rows = [
        ("PINS", "$22.60", "$27.78 (+23%)", "Buy, 35 analysts", "Durable — confirmed\n(10+ qtrs sustained >36%)",
         "Entry already confirmed. Exit watch: 2 straight qtrs back below ~20%", TINT_GOOD),
        ("META", "$656.73", "$828.34 (+26%)", "Strong Buy, 58 analysts", "Reversing\n(peak 23.4%→~10%)",
         "Exit already triggered per data. Re-entry watch: 2 straight qtrs back above ~18%", TINT_WARNING),
        ("ADBE", "$230.61", "$272.48 (+18%)", "Hold, 33 analysts", "No clear trend\n(noisy, 8-26% range)",
         "No signal-based trigger — insufficient directional evidence either way", TINT_NEUTRAL),
        ("FDX", "$313.74", "$350.99 (+12%)", "Buy, 24 analysts", "New breakout\n(unconfirmed cause, n=52)",
         "Watch next 1-2 qtrs: sustained >30% share = confirms; reversion = likely noise", TINT_NEUTRAL),
    ]

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    table.autofit = False
    for i, cell in enumerate(table.rows[0].cells):
        cell.width = Inches(col_widths[i])
        shade_cell(cell, HEADER_SHADE)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        add_run(p, headers[i], bold=True, size=7.0, color=RGBColor(0xFF, 0xFF, 0xFF))

    for r, row_data in enumerate(rows, start=1):
        tint = row_data[-1]
        for c, value in enumerate(row_data[:-1]):
            cell = table.rows[r].cells[c]
            cell.width = Inches(col_widths[c])
            shade_cell(cell, tint)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 0.95
            if c == 0:
                add_run(p, value, bold=True, size=6.8, color=INK_PRIMARY)
            else:
                add_run(p, value, size=6.5, color=INK_SECONDARY)

    body_paragraph(doc,
        "Bottom line: treat the entry/exit triggers as confirmation of a strategic hiring shift, not a "
        "trade-timing tool — no version of this data has been shown to lead stock price. The price/consensus "
        "columns are context for sizing conviction (e.g. Meta's Strong Buy/58-analyst consensus is a stronger "
        "backdrop than Adobe's Hold), not outputs of the alt-data model itself.", size=7.4, space_after=6)

    disclaimer = doc.add_paragraph()
    disclaimer.paragraph_format.space_before = Pt(6)
    pPr2 = disclaimer._p.get_or_add_pPr()
    pBdr2 = OxmlElement("w:pBdr")
    top2 = OxmlElement("w:top")
    top2.set(qn("w:val"), "single")
    top2.set(qn("w:sz"), "4")
    top2.set(qn("w:space"), "4")
    top2.set(qn("w:color"), "c3c2b7")
    pBdr2.append(top2)
    pPr2.append(pBdr2)
    add_run(disclaimer,
            "Hypothetical research prepared for illustrative/educational purposes only. Not investment "
            "advice, not a research report, and not an offer or solicitation to buy or sell any security. "
            "No position held or disclosed. All data sourced as cited; price/consensus figures reflect a "
            "single point in time (2026-07-13) and will have moved.",
            italic=True, size=6.8, color=INK_MUTED)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUTPUT_DIR / "h1b_ai_hiring_one_pager.docx"
    doc.save(out_path)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    build()
