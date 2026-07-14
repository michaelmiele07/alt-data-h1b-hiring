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
