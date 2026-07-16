# H-1B Filing Mix as an AI-Hiring-Investment Signal

An alternative-data diligence project: does a company's H-1B filing mix — specifically,
the share of its filings going to AI/ML job titles — predict stock returns?

**Answer: no, across six independent tests.** And that's the point. Most alt-data
evaluation work ends in a kill decision; this repo documents the full cycle honestly —
including a raw-return correlation (r=0.05, p=0.002, n=3,979) that *looked* significant
until market-adjustment revealed it was pure beta (r=0.006, p=0.688). A naive backtest
would have shipped a false positive.

What the data **is** good for: surfacing corporate AI-hiring pivots that never make
headlines. The hiring mix itself is disclosed nowhere else in the public record, and it
caught Pinterest's structural break ~8 months before the company's AI narrative went
public. Final deliverable: [output/h1b_ai_hiring_one_pager.pdf](output/h1b_ai_hiring_one_pager.pdf).

## Headline results

| Test | r | p | Verdict |
|---|---|---|---|
| Raw forward return (pooled, n=3,979) | 0.050 | 0.002 | "Significant" — but see next row |
| Excess return vs. S&P 500 (same panel) | 0.006 | 0.688 | Null — the raw result was market beta |
| Excess return, by market-cap tier (3 tiers) | -0.04–0.06 | 0.13–0.21 | Null in every tier |
| AI-role wage growth vs. excess return | 0.006 | 0.764 | Null |
| Next-quarter EPS surprise (n=838) | -0.003 | 0.942 | Null |

Qualitatively, the signal identified real, primary-source-verified strategy shifts:
Pinterest (durable break, 10+ quarters), Meta (rise and reversal tracking the
Superintelligence Labs spree and Aug 2025 freeze), and breakout candidates FedEx,
Dropbox, and GoDaddy with dated, coincident catalysts in the exact breakout quarter.

## Data sources (all free, all public)

- **DOL OFLC LCA disclosure files** — 17 quarters (FY2022–FY2026 Q1), 2.5M rows of
  certified H-1B/H-1B1/E-3 applications. Published ~5–7 weeks after quarter end.
- **SEC EDGAR company registry** — 10,408 public companies, for employer→ticker matching.
- **Yahoo Finance (via yfinance)** — prices, S&P 500 benchmark, market caps, analyst
  consensus, EPS surprise history.

## Pipeline

Run in order (Python 3.9+, `pip install -r requirements.txt`):

| Step | Script | What it does |
|---|---|---|
| 1 | `scripts/fetch_lca_disclosure.py` | Downloads quarterly LCA files |
| 2 | `scripts/normalize_lca.py` | Unifies schema, filters to certified cases, annualizes wages |
| 3 | `scripts/match_lca_tickers.py` | Employer→ticker via SEC EDGAR + curated overrides |
| 4 | `scripts/build_ai_hiring_signal.py` | Flags AI/ML titles, computes share-of-mix per ticker/quarter |
| 5 | `scripts/build_price_correlation.py` | Signal vs. forward returns |
| 6 | `scripts/fetch_market_caps.py` | Market caps for tier segmentation |
| 7 | `scripts/build_advanced_analysis.py` | Excess returns, cap tiers, wage growth, significance |
| 8 | `scripts/build_earnings_surprise_test.py` | Signal vs. next-quarter EPS surprise |
| 9 | `scripts/scan_breakouts.py` | Screens all 2,009 companies for share-jump breakouts |
| 10 | `scripts/test_breakout_false_positives.py` | Null-model false-positive rate for the screen |
| 11 | `scripts/build_trend_chart.py`, `build_workflow_diagram.py`, `build_doc.py` | Charts + final document |

Two large intermediates (`lca_certified_normalized.csv` ~361MB, `lca_matched.csv` ~144MB)
are gitignored; steps 2–3 regenerate them.

## Methodological notes worth stealing

- **The Akamai quirk:** dol.gov rejects requests with spoofed browser User-Agents but
  accepts plain, undisguised `requests` calls. The fetcher deliberately sends no custom
  User-Agent — counterintuitive, confirmed by A/B testing, documented in the docstring.
- **Entity-matching false positives:** generic short company names ("Fermi", "Citizens",
  "Orange") collide with unrelated employers under prefix matching. Five confirmed false
  positives are explicitly excluded, with rationale, in `match_lca_tickers.py`.
- **Share, not count:** raw AI-filing counts just rank whoever files the most H-1Bs
  (Amazon, Cognizant). The signal is AI filings as a share of each company's own total.
- **Screen your screen:** ranking ~2,000 companies by their biggest quarterly jump
  guarantees false positives. A null simulation (constant hiring mix per company,
  binomial noise, 500 runs) shows ~60% of screen hits at the ≥20-point level are
  expected by chance — so nothing from the screen is reported without a primary-source
  check, and unconfirmed cases are disclosed rather than dropped
  (`test_breakout_false_positives.py`).
- **Fiscal-calendar trap:** DOL fiscal quarters (Q1 = Oct–Dec) match no company's fiscal
  calendar. All cross-referencing converts to calendar dates first, verified empirically
  from `RECEIVED_DATE` rather than assumed.

Full research log, including every validation check and its outcome (confirmed /
plausible / unconfirmed): [data/processed/validation_notes.md](data/processed/validation_notes.md).

## Limitations

- Publication lag (~5–7 weeks) means news leads this data for heavily covered mega-caps;
  the edge is confined to under-covered shifts.
- LCA filings cover foreign-national hiring only — a proxy for, not a census of,
  engineering hiring.
- Job-title keyword matching misses AI work done under generic titles ("Software
  Engineer") and the analysis window (2022–2026) covers a single macro regime.

---

*Hypothetical research for illustrative/educational purposes only. Not investment advice.
Price/consensus figures are point-in-time snapshots and will have moved.*
