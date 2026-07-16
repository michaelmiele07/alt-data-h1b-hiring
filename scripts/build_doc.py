"""
Builds the H-1B/LCA AI-hiring case study, structured as:
Business Problem -> Alt Data Source -> Methodology/Models (workflow
diagram) -> Actionable Insights (trend chart) -> [page break] ->
Six-test robustness table -> Business Impact -> Investment Recommendation
-> Appendix (extended breakout scan).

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

# Real, current, sourced (Yahoo Finance analyst-consensus aggregation) —
# NOT derived from the H-1B signal. Captured 2026-07-13/14.
COMPANIES = [
    dict(ticker="PINS", price="$22.60", target="$27.78 (+23%)", analysts="Buy, 35 analysts",
         signal="Durable — confirmed\n(10+ qtrs sustained >36%)",
         trigger="Confirmed. Exit watch: 2 straight qtrs back below ~20% share.",
         tint=TINT_GOOD),
    dict(ticker="META", price="$656.73", target="$828.34 (+26%)", analysts="Strong Buy, 58 analysts",
         signal="Reversing\n(peak 23.4% → ~10%)",
         trigger="Triggered. Re-entry watch: 2 straight qtrs back above ~18% share.",
         tint=TINT_WARNING),
    dict(ticker="ADBE", price="$230.61", target="$272.48 (+18%)", analysts="Hold, 33 analysts",
         signal="No clear trend\n(noisy, 8-26% range)",
         trigger="No trigger — insufficient directional evidence.",
         tint=TINT_NEUTRAL),
    dict(ticker="FDX", price="$313.74", target="$350.99 (+12%)", analysts="Buy, 24 analysts",
         signal="New breakout\n(plausible catalyst, n=52)",
         trigger="Watch next 1-2 qtrs: sustained >30% share confirms; reversion = noise.",
         tint=TINT_NEUTRAL),
    dict(ticker="DBX", price="$29.97", target="$26.17 (-13%)", analysts="6 analysts, no consensus rating",
         signal="New breakout\n(coincident catalyst, n=23)",
         trigger="Watch next 1-2 qtrs: sustained >30% share confirms; reversion = noise.",
         tint=TINT_NEUTRAL),
    dict(ticker="GDDY", price="$91.51", target="$112.14 (+23%)", analysts="14 analysts, no consensus rating",
         signal="New breakout\n(coincident catalyst, n=26)",
         trigger="Watch next 1-2 qtrs: sustained >20% share confirms; reversion = noise.",
         tint=TINT_NEUTRAL),
]

# Additional breakout-scan candidates, held out of the main recommendation
# table because validation came back plausible-at-best or unconfirmed —
# reported here rather than dropped, per the honest-null standard applied
# throughout this project.
APPENDIX_ROWS = [
    ("RDDT — Reddit", "2024 Q1 (Jan-Mar)", "25% → 50%", "18",
     "Plausible: Google's $60M/yr AI data-licensing deal landed in-quarter, but the IPO "
     "(same quarter) is a likely confound and the prior-quarter base is tiny (n=8)."),
    ("ZM — Zoom", "2025 Q3 (Jul-Sep)", "13% → 35%", "20",
     "Plausible: AI Companion 3.0 was announced the following quarter (Nov 2025 call) — "
     "directionally consistent, not an exact-quarter match."),
    ("TDOC — Teladoc", "2025 Q1 (Jan-Mar)", "0% → 24%", "34",
     "Unconfirmed: no AI product or initiative announcement found in this exact quarter."),
    ("ABNB — Airbnb", "2024 Q3 (Jul-Sep)", "5% → 26%", "46",
     "Unconfirmed: the Nov 2024 call discussed general product investment, no AI-specific catalyst."),
]


def add_run(paragraph, text, bold=False, italic=False, size=8.0, color=None, font="Calibri"):
    run = paragraph.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    run.font.name = font
    if color:
        run.font.color.rgb = color
    return run


def section_heading(doc, text, size=10.2, space_before=4, space_after=1):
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


def bullet(doc, label, text, size=8.2):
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
    add_run(p, "EXECUTIVE SUMMARY  ", bold=True, size=8.0, color=INK_PRIMARY)
    add_run(p, text_lines[0], size=8.0, color=INK_SECONDARY)
    for line in text_lines[1:]:
        p2 = cell.add_paragraph()
        p2.paragraph_format.space_after = Pt(0)
        add_run(p2, line, size=8.0, color=INK_SECONDARY)
    return table


def stats_table(doc, headers, rows, col_widths, body_size=6.6, header_size=6.8):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    table.autofit = False
    for i, cell in enumerate(table.rows[0].cells):
        cell.width = Inches(col_widths[i])
        shade_cell(cell, HEADER_SHADE)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        add_run(p, headers[i], bold=True, size=header_size, color=RGBColor(0xFF, 0xFF, 0xFF))
    for r, row_data in enumerate(rows, start=1):
        shade = "FFFFFF" if r % 2 else TINT_NEUTRAL
        for c, value in enumerate(row_data):
            cell = table.rows[r].cells[c]
            cell.width = Inches(col_widths[c])
            shade_cell(cell, shade)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 0.95
            add_run(p, value, size=body_size, bold=(c == 0), color=INK_SECONDARY if c else INK_PRIMARY)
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
            bold=True, size=14.5, color=INK_PRIMARY)

    byline = doc.add_paragraph()
    byline.paragraph_format.space_after = Pt(5)
    add_run(byline,
            "Alternative Data Case Study  |  DOL OFLC H-1B/LCA Disclosure Data  |  "
            "Michael Miele • michaelmiele07@gmail.com",
            italic=True, size=8.6, color=INK_MUTED)

    # Executive summary callout
    bordered_box(doc, [
        "Tested whether a company's H-1B filing mix — the share going to AI/ML job titles — predicts "
        "stock returns. Across 6 independent tests, the answer is consistently no.",
        "What it IS good for: surfacing AI-hiring pivots that never make headlines — the hiring mix itself "
        "is disclosed nowhere else. Six cases inside, checked against primary sources, reported honestly "
        "including where the story falls short.",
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
        "Can a company's H-1B filing mix — the share going to AI/ML job titles, and how that share moves "
        "over time — signal where it's actually redirecting hiring investment, ahead of its own public AI "
        "narrative? This uses free, official Dept. of Labor disclosure data that existing tools treat as a "
        "static lookup, not a longitudinal signal.", size=8.2)

    # 2. ALT DATA SOURCE
    section_heading(doc, "2. ALT DATA SOURCE")
    bullet(doc, "DOL OFLC LCA Disclosure Data", "quarterly Excel files covering every certified H-1B/H-1B1/E-3 "
           "labor certification — employer, job title, wage, worksite, case status, filing date. Free, public, "
           "no key required. 17 quarters (FY2022–FY2026 Q1), 2.5M raw rows.")
    bullet(doc, "Access note", "dol.gov blocks requests with a spoofed browser User-Agent (Akamai bot "
           "protection) but allows plain, undisguised requests — this fetcher deliberately sends none.")
    bullet(doc, "SEC EDGAR company registry", "10,408 public companies, used to match LCA employer names to "
           "tickers (reused from a prior WARN-notice project).")
    bullet(doc, "Publication lag", "OFLC posts each quarter's file ~5-7 weeks after quarter end (e.g. the "
           "Apr-Jun 2025 file posted Aug 15, 2025) — every claim below about \"catching\" a shift is net of "
           "this lag.")

    # 3. METHODOLOGY / MODELS
    section_heading(doc, "3. METHODOLOGY / MODELS", space_before=3)
    add_centered_picture(doc, OUTPUT_DIR / "chart_workflow_diagram.png", Inches(7.3))
    body_paragraph(doc,
        "Filtered to CERTIFIED cases (91.8% of raw filings). Matched employers to 2,009 tickers via SEC EDGAR "
        "plus a curated override list for name mismatches; excluded 5 confirmed false-positive matches "
        "(generic short names like “Fermi” colliding with unrelated companies). AI/ML relevance flagged via "
        "job-title keywords OR official SOC codes (Data Scientists; Computer and Information Research "
        "Scientists). Signal = AI-flagged filings as a SHARE of each company's total filings per quarter — "
        "share matters more than raw count, which is dominated by whoever files the most H-1Bs overall "
        "(Amazon, Cognizant).", size=8.0)

    # 4. ACTIONABLE INSIGHTS
    section_heading(doc, "4. ACTIONABLE INSIGHTS", space_before=3)
    add_centered_picture(doc, OUTPUT_DIR / "chart_ai_hiring_trend.png", Inches(6.8))
    body_paragraph(doc,
        "Pinterest is the standout: AI-filing share jumped from ~5-10% to a sustained 36-54% starting Q4 "
        "FY2023 and never fell back — the most durable shift found. This aligns with CEO Bill Ready's "
        "AI-first strategy and Jan 2026 layoffs reallocating headcount toward AI, though no single Q4 2023 "
        "catalyst explains the exact timing of the break — an honest gap, not a forced narrative. Meta is "
        "the cleaner confirming case: share rose to a 23.4% peak in Q3 FY2025 alongside the well-publicized "
        "“Meta Superintelligence Labs” recruiting spree, then fell back exactly when Meta's August 2025 "
        "hiring freeze was reported. Adobe is a noisy, non-directional contrast case.", size=7.9)
    body_paragraph(doc,
        "Scanning all 2,009 matched companies (not just the top 25 by volume) for the sharpest breakouts "
        "surfaced more candidates. Three have dated, primary-sourced catalysts in the exact breakout "
        "quarter — FedEx (Surround AI platform, Aug 2024; Nimble robotics alliance, Sept 2024), Dropbox "
        "(Dash AI search beta, Q2 2024), and GoDaddy (Airo AI site-builder rollout, Q1 2024) — coincident "
        "and well-timed, though timing alignment is not causal proof. Four more — Reddit, Zoom, Teladoc, "
        "Airbnb — were plausible-at-best or unconfirmed; full detail in the Appendix.", size=7.9)

    doc.add_page_break()

    tbl_head = doc.add_paragraph()
    tbl_head.paragraph_format.space_before = Pt(2)
    tbl_head.paragraph_format.space_after = Pt(2)
    add_run(tbl_head, "DOES THIS PREDICT PRICE? SIX INDEPENDENT TESTS", bold=True, size=8.4, color=INK_PRIMARY)

    stats_rows = [
        ("Raw stock return (pooled, n=3,979)", "0.050", "0.002", "Looked significant — but see next row"),
        ("Excess return vs. S&P 500 (same panel)", "0.006", "0.688", "Not significant — prior row was market beta"),
        ("Excess return, Small/Mid-cap tier", "-0.039", "0.211", "Not significant"),
        ("Excess return, Large-cap tier", "0.031", "0.133", "Not significant"),
        ("Excess return, Mega-cap tier", "0.062", "0.154", "Not significant"),
        ("AI-role wage growth vs. excess return", "0.006", "0.764", "Not significant"),
        ("Earnings surprise %, next quarter (n=838)", "-0.003", "0.942", "Not significant"),
    ]
    stats_table(doc, ["Test", "r", "p-value", "Verdict"], stats_rows, [3.3, 0.6, 0.7, 2.7], body_size=7.1, header_size=7.3)
    body_paragraph(doc,
        "Every refinement — market adjustment, size segmentation, a second signal, a different outcome "
        "variable — returns the same answer: no demonstrated relationship. The one “significant” number in "
        "the table is a confound, reported here because it would have been the wrong headline.",
        size=7.9, space_after=3)

    # 5. BUSINESS IMPACT
    section_heading(doc, "5. BUSINESS IMPACT", space_before=3)
    body_paragraph(doc,
        "This is a mix-shift monitor, not a scored backtest: it flags which companies are genuinely "
        "redirecting hiring toward AI/ML versus which show noisy, non-directional patterns. Where it wins "
        "and loses on timing, honestly: for heavily covered mega-caps the news leads the data — Meta's "
        "hiring freeze was reported Aug 2025, ~3 months before filings would show it. The edge is where the "
        "shift isn't newsworthy: Pinterest's structural break (Oct-Dec 2023 filings) was visible by Feb "
        "2024, roughly eight months before the Performance+ launch and a year before management called 2024 "
        "\"transformative\" — and a hiring-mix shift is itself disclosed nowhere else in the public record.",
        size=8.2)

    # 6. INVESTMENT RECOMMENDATION
    section_heading(doc, "6. INVESTMENT RECOMMENDATION", space_before=3)
    body_paragraph(doc,
        "This signal has NOT been shown to predict returns (Section 4) — the reads below are strategy-"
        "confirmation, not price targets. Price/consensus are real, current, from analyst-consensus "
        "aggregation (Yahoo Finance), not calculated from the H-1B signal. The trigger column describes "
        "changes in AI-hiring-mix share — a filing-behavior threshold, NOT a price level — so it's a "
        "conviction check, never a timing tool.", size=8.0)

    col_widths = [0.55, 0.65, 1.0, 1.55, 1.35, 2.15]
    headers = ["Ticker", "Price", "Consensus Tgt", "Analyst View", "Signal Read", "Hiring-Mix Trigger (not a price signal)"]

    table = doc.add_table(rows=1 + len(COMPANIES), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    table.autofit = False
    for i, cell in enumerate(table.rows[0].cells):
        cell.width = Inches(col_widths[i])
        shade_cell(cell, HEADER_SHADE)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        add_run(p, headers[i], bold=True, size=7.2, color=RGBColor(0xFF, 0xFF, 0xFF))

    for r, co in enumerate(COMPANIES, start=1):
        values = [co["ticker"], co["price"], co["target"], co["analysts"], co["signal"], co["trigger"]]
        for c, value in enumerate(values):
            cell = table.rows[r].cells[c]
            cell.width = Inches(col_widths[c])
            shade_cell(cell, co["tint"])
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 0.95
            if c == 0:
                add_run(p, value, bold=True, size=7.1, color=INK_PRIMARY)
            else:
                add_run(p, value, size=6.8, color=INK_SECONDARY)

    body_paragraph(doc,
        "Bottom line: these are conviction checks on a strategic hiring shift, not trade-timing tools — no "
        "version of this data leads stock price. Price/consensus columns size conviction (e.g. Meta's Strong "
        "Buy/58-analyst backdrop vs. Adobe's Hold), not outputs of the alt-data model.", size=7.9, space_after=4)

    # APPENDIX
    appendix_head = doc.add_paragraph()
    appendix_head.paragraph_format.space_before = Pt(2)
    appendix_head.paragraph_format.space_after = Pt(1)
    add_run(appendix_head, "APPENDIX — EXTENDED BREAKOUT SCAN (held out of Section 6, not fully confirmed)",
            bold=True, size=8.2, color=INK_PRIMARY)
    body_paragraph(doc,
        "Screening ~2,000 companies for their single biggest quarterly jump invites false positives, so the "
        "base rate was measured directly: the screen flags 46 companies with a ≥20-point share jump, but a "
        "null simulation in which no company ever changes its hiring mix (500 runs, binomial noise around "
        "each company's own long-run AI share, same filing volumes and eligibility rules) still produces "
        "~28 flags on average (90% range 21-36). Roughly 60% of screen hits are therefore expected to be "
        "noise — which is why nothing from this screen is reported without a primary-source check, and why "
        "the unconfirmed cases below are disclosed rather than dropped.", size=7.6, space_after=3)
    stats_table(doc,
        ["Ticker / Company", "Breakout Qtr (cal.)", "Share Jump", "N", "Validation note"],
        APPENDIX_ROWS, [1.1, 1.05, 0.85, 0.35, 3.85], body_size=6.8, header_size=7.0)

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
            "single point in time (2026-07-14) and will have moved.",
            italic=True, size=7.2, color=INK_MUTED)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUTPUT_DIR / "h1b_ai_hiring_one_pager.docx"
    doc.save(out_path)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    build()
