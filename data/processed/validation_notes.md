# Earnings/investor validation research notes

Researched via WebSearch/WebFetch against primary sources. Captured 2026-07-13.

## Pinterest (PINS) — AI-share of H-1B filings jumped from ~5-10% (2022-2023) to a sustained 36-54% starting Q4 FY2023 (Oct-Dec 2023), continuing through Q1 2026

**Confirmed facts:**
- Bill Ready became CEO June 2022; Pinterest's AI push (GPU-based serving, LLM-driven "guided search," visual search) accelerated through 2023-2024.
- "Performance+" AI ad suite formally launched Oct 1, 2024 (Q4 FY2024).
- Feb 6, 2025 Q4'24 earnings call: Ready called 2024 "transformative" — first $1B+ revenue quarter (Q4'24 revenue +18% to $1.15B; FY2024 revenue +19% to $3.64B); noted 15% of codebase was AI-generated.
- Jan 27, 2026: Pinterest announced ~15% staff layoffs (~700 of ~4,666 employees), explicitly reallocating headcount toward AI-focused roles/products; $35-45M restructuring charge, completion targeted Q3 2026.

**Assessment:** Directionally well-supported for 2024-2026 — Ready's AI-first strategy, the Performance+ launch, and the Jan 2026 AI-focused layoffs all plausibly explain why AI's *share* of a shrinking/refocused hiring pool stayed elevated for two-plus years. However, the PRECISE initial Q4 FY2023 spike (the structural break itself) is NOT explained by one single documented catalyst in that exact quarter — no specific Q4 2023 product launch or reorg announcement was found. Honest read: confirms the multi-year direction, doesn't pin down the exact trigger quarter.

## Meta (META) — AI-share of H-1B filings rose from ~7-9% (2022) to a peak of 23.4% in Q3 FY2025 (Jul-Sep 2025), then pulled back to ~10-13% by Q1 2026

**Confirmed facts:**
- Meta's AI infrastructure capex rose steadily through 2024-2025; 2026 capex guidance raised multiple times (from $115-135B to $125-145B per CFO Susan Li, Q4'25 call), driven by "Meta Superintelligence Labs" (MSL) buildout.
- Summer 2025: aggressive, well-publicized AI recruiting spree (50+ hires from OpenAI, Google, Apple, xAI, Anthropic) coinciding with MSL's launch — aligns with the Q3 2025 peak.
- Aug 21, 2025 (CNBC): Meta froze AI hiring after splitting MSL into four teams — aligns with the pullback starting Q4 2025.
- May 2026 (NPR): Meta cut ~8,000 jobs (10% of workforce) and scrapped 6,000 open reqs specifically to redirect funds to AI infrastructure capex.

**Assessment:** Strong, well-documented match — the LCA data's Q3 2025 peak and subsequent decline track almost exactly with the reported hiring spree and August 2025 freeze/reorg. This is the cleaner of the two confirming cases.

## Bottom line (round 1)
2 of 2 deeply-checked companies show real-world alignment, though at different confidence levels: Meta's is a precise, well-timed match; Pinterest's confirms the multi-year direction but not the exact trigger quarter. Both are reported honestly in the final deliverable rather than smoothing over the Pinterest nuance.

---

# Round 2: robustness checks + breakout scan (2026-07-13, later same day)

## FedEx (FDX) — surfaced by scanning all 2,009 matched companies (not just the top 25 by volume) for the sharpest AI-hiring-share breakouts. AI-share jumped from 7.3% to 44.2% in fiscal Q4 2024 (calendar Jul-Sep 2024), on a base of 52 total filings — large enough to not be pure small-N noise.

**Confirmed facts:**
- FedEx Surround® (AI/ML supply-chain monitoring platform) launched Aug 20, 2024.
- FedEx-Nimble alliance (AI-robotics/autonomous fulfillment, equity investment) announced Sept 5, 2024; FedEx later led Nimble's $106M Series C (Oct 23, 2024, $1B valuation).
- Q1 FY2025 earnings call (Sept 19, 2024): CEO Raj Subramaniam discussed AI-enabled capacity-alignment tools and generative-AI exploration as part of the DRIVE cost program — incremental commentary, not a new-initiative announcement.

**Assessment:** Real, dated, primary-sourced catalysts (Surround, Nimble) coincide with the exact quarter of the filing-mix shift — but no FedEx statement directly links the H-1B title-mix change to these initiatives. The connection is plausible and well-timed, not confirmed. Reported as such, not as a clean causal match like Meta.

## Statistical robustness checks on the core price-correlation finding

Per explicit request to dig deeper before accepting a flat null result at face value, ran four additional tests:

1. **Excess (market-adjusted) returns**: the original RAW-return correlation (r=0.05) was technically "significant" (p=0.002) purely because of enormous sample size (n=3979) — but after subtracting the SPY return over the same window (isolating company-specific performance from broad market moves), the correlation collapses to r=0.006, p=0.688, NOT significant. The original "significant" result was market-beta, not a real company-specific signal.
2. **Market-cap segmentation**: split the panel into Small/Mid (<$10B), Large ($10-200B), Mega (>$200B) tiers. None show a significant relationship (p=0.211, 0.133, 0.154 respectively) — the null result isn't hiding a real small-cap effect.
3. **Wage growth as an alternate signal**: AI-role wage QoQ growth vs excess forward return: r=0.006, p=0.764 — also null.
4. **Earnings surprise (not price)**: tested AI-hiring share against the following quarter's EPS surprise % (real consensus-vs-actual data via yfinance, top 50 companies by filing volume, n=838): r=-0.003, p=0.942 — also null.

## Bottom line (round 2)
Every refinement (excess returns, size segmentation, wage growth, earnings surprise) confirms the same honest conclusion: this signal has no demonstrated quantitative relationship with subsequent stock performance or earnings execution, by any reasonable test. It remains a genuine, validated qualitative strategy-shift monitor (Pinterest, Meta, and now FedEx as a plausible-but-unconfirmed case) — not a quantitative trading factor.

---

# Round 3: validating the next 6 breakout candidates (2026-07-14)

Widened validation beyond the original top-25-by-volume set to the next 6 sharpest breakouts surfaced by `scan_breakouts.py` (all N≥18 filings, to avoid pure small-N noise). Researched via WebSearch against primary sources (earnings calls, SEC 8-Ks, contemporaneous news). Fiscal-quarter labels use this project's DOL-FY convention (Q1=Oct-Dec prior year, Q2=Jan-Mar, Q3=Apr-Jun, Q4=Jul-Sep) — NOT each company's own fiscal calendar.

## Dropbox (DBX) — CONFIRMED. AI-share 8.9%→34.8% in fiscal Q3 2024 (calendar Apr-Jun 2024), n=23.
Dropbox's Q2 2024 earnings call (reported Aug 2024, covering the Apr-Jun quarter) discussed active beta expansion of Dash, its AI-powered universal search product — improving search-success-rate and engagement metrics in that exact window. Clean, well-timed match.

## GoDaddy (GDDY) — CONFIRMED. AI-share 0%→23.1% in fiscal Q2 2024 (calendar Jan-Mar 2024), n=26.
GoDaddy Airo, an AI-driven "idea to online in minutes" product, began rolling out to GoDaddy's existing 21M-customer base in March 2024 — inside the exact breakout quarter. Clean, well-timed match.

## Reddit (RDDT) — PLAUSIBLE, with a real caveat. AI-share 25%→50% in fiscal Q2 2024 (calendar Jan-Mar 2024), n=18 (prior quarter n=8).
Google's $60M/year deal to license Reddit content for AI training was reported Feb 21, 2024 — squarely inside the quarter, and it plausibly drove real engineering/ML investment (site search, data infrastructure). But Reddit also filed for its IPO the next day (Feb 22, 2024) and went public Mar 21, 2024, in the same quarter — a broad pre-IPO hiring surge across all functions is a real confound, and the tiny prior-quarter base (8 filings) makes the share swing statistically fragile. Reported as plausible, not clean.

## Zoom (ZM) — PLAUSIBLE, adjacent-quarter timing. AI-share 13.4%→35% in fiscal Q4 2025 (calendar Jul-Sep 2025), n=20.
Zoom's own fiscal year starts in February, so its fiscal Q3 FY2026 covers Aug-Oct 2025 — one month later than this project's Jul-Sep breakout window. AI Companion 3.0 and an "AI-first system of action" strategy were announced on that Nov 2025 earnings call. Directionally consistent (hiring ahead of an adjacent-quarter product announcement) but not an exact-quarter match.

## Teladoc (TDOC) — UNCONFIRMED. AI-share 0%→23.5% in fiscal Q2 2025 (calendar Jan-Mar 2025), n=34.
No AI product or initiative announcement found in this exact window. Teladoc's documented AI moments — a fall-risk-prediction pilot (2024) and the "Clarity" hospital-safety platform (Oct 2025) — fall well outside this quarter. Reported honestly as a filing-mix shift with no confirmable public catalyst.

## Airbnb (ABNB) — UNCONFIRMED. AI-share 4.9%→26.1% in fiscal Q4 2024 (calendar Jul-Sep 2024), n=46.
The Nov 7, 2024 earnings call covering this quarter discussed general product-development investment growth but no AI-specific initiative. Airbnb's major AI moves (CTO hire from Meta, AI-native search, majority-AI-written code) are all 2025-2026 news, well after this breakout quarter. No confirmable catalyst.

## Bottom line (round 3)
2 of 6 additional candidates (Dropbox, GoDaddy) check out as cleanly as Meta — added to the main recommendation table. 2 more (Reddit, Zoom) are plausible but carry a real confound or timing gap — reported honestly rather than oversold. 2 (Teladoc, Airbnb) have no confirmable catalyst — reported as unconfirmed rather than dropped, consistent with this project's honest-null standard.

---

# Round 4: pre-review hardening (2026-07-16)

Improvements made in response to a "would this survive a hedge-fund reader" self-review:

1. **Publication lag quantified**: OFLC posts each quarter's disclosure file ~5-7 weeks after quarter end (verified against actual release dates: Apr-Jun 2025 file posted Aug 15, 2025; Oct-Dec 2025 file posted early Feb 2026). Added to Section 2 and used to honestly re-frame Business Impact: for heavily covered mega-caps the news LEADS the data (Meta's freeze was reported Aug 21, 2025, ~3 months before filings would show it), while the edge is in under-covered shifts (Pinterest's Oct-Dec 2023 break was visible in filings by ~Feb 2024, ~8 months before Performance+ launched and ~12 months before the "transformative year" call).

2. **Breakout-screen false-positive base rate measured** (`test_breakout_false_positives.py`): the screen flags 46 companies with a max eligible share-jump ≥20 points. A null model where no company ever changes its mix (each quarter's AI count = Binomial(total filings, company's pooled long-run AI share); identical volumes and ≥8-filing eligibility rule; 500 sims, seed 42) produces mean 27.9 flags (sd 4.5, 5th-95th pct 21-36). So ~60% of screen hits are expected to be pure noise — quantitatively justifying the mandatory primary-source validation step, and consistent with 2 of 6 researched candidates coming back unconfirmed.

3. **Language calibration**: "confirmed catalyst" (Dropbox, GoDaddy) softened to "coincident catalyst" — timing alignment is not causal proof. Also fixed a miscount in Section 4 ("Three more" preceding four names).

4. Byline placeholder replaced with real contact details.
