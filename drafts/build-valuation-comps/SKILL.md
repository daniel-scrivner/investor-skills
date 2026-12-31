---
name: build-valuation-comps
description: Build a normalized, auditable public-company comparable valuation table from primary filings. Enforces explicit peer-set rationale and exclusion codes, standardized EV and denominator definitions, LTM/NTM and currency normalization, median/IQR distribution stats, justified outlier handling, and target positioning.
version: 1.0.0
license: MIT
---

# Build Valuation Comps

Use this skill for relative-valuation questions ("is X expensive vs. peers?", "what multiple should X trade at?", "how does X compare on EV/EBIT, EV/FCF, and ROIC vs. its peer group?").

---

## Non-Negotiables

1. **Explicit peer-set rationale.** Justify every included peer on business model, unit economics, and end-market exposure—never blindly copy a proxy statement's executive-compensation peer group.
2. **Explicit exclusion log.** List close/obvious peers you excluded and give a concrete reason code (e.g., `MIX_CONGLOMERATE`, `NEGATIVE_EBIT`, `DISTRESSED_LEVERAGE`, `PENDING_M&A`, `DIFFERENT_ACCOUNTING_BASIS`).
3. **Standardized EV and denominator definitions.** Apply the exact same formula to the target and every peer:
   - **Market Cap:** Share price (same as-of date) × diluted share count from latest filing.
   - **Enterprise Value (EV):** Market Cap + Total Debt (including finance leases; state whether operating leases are included and match the denominator!) + Preferred Equity + Minority Interest − Unrestricted Cash & Short-Term Investments.
   - **GAAP before non-GAAP:** Compute **EV/EBIT (GAAP)** and **EV/FCF** alongside any EV/EBITDA or EV/Sales multiples. Never compare one company's Adjusted EBITDA (excluding SBC) to a peer's GAAP EBITDA.
4. **Consistent period & currency basis.** Align all peers to the same reporting basis (e.g., LTM through most recent quarter, or calendarized FY+1 NTM) and convert to a single reporting currency with stated FX date when comparing cross-border issuers.
5. **Distribution stats must include Median, Mean, and Interquartile Range (IQR: 25th–75th percentile).** Never rely on a simple average alone.
6. **Justified outlier policy.** Never silently drop an inconvenient outlier. Keep it visible in the table, flag why it is an outlier (e.g., depressed trough earnings, negative denominator marked `NM`), and show stats with and without it if material.
7. **No investment advice.** Show where the target sits in the distribution and what economic differences explain the premium or discount—do not issue buy/sell recommendations.

---

## Workflow

1. **Define valuation scope:** Whole company vs. sum-of-the-parts (SOTP) segment comps.
2. **Assemble peer set (typically 5–10 peers):** Document inclusion criteria and the exclusion table with reason codes.
3. **Set normalization policy:** State currency, FX date, price as-of date, LTM/NTM window, lease treatment, SBC treatment, and `NM` threshold (e.g., negative or >100x earnings multiples).
4. **Pull primary-filing inputs & compute table:** For target and each peer, gather Market Cap, EV, LTM Revenue, Revenue Growth (YoY & 3Y/5Y CAGR), Gross Margin, GAAP EBIT Margin, FCF Margin, ROIC, Net Debt/EBITDA, EV/Sales, EV/EBIT, EV/FCF, and P/E (GAAP). Cite each filing period and date.
5. **Calculate distribution summary:** Compute Peer Median, Mean, 25th percentile, 75th percentile, Min, and Max (excluding the target from peer stats).
6. **Position the target:** State the target's percentile rank and % premium/discount to peer median on each multiple, then test whether that gap is explained by superior/inferior fundamentals (growth, margin, ROIC, leverage, capital intensity, moat durability).

---

## Output Format

1. **Summary Verdict (Answer First):** One to two sentences stating where the target trades vs. the peer median (e.g., EV/EBIT and EV/FCF premium/discount, as-of date) and the primary fundamental driver.
2. **Normalization Policy & As-Of Metadata** (price date, currency/FX date, EV formula, lease/SBC/NM rules).
3. **Peer Set & Exclusion Log** (included peers with rationale; excluded peers with reason codes).
4. **Normalized Comps Table** (target row + peer rows + Peer Median / Mean / 25th / 75th summary rows; explicit units, currency, and period headers; `NM` or `N/A` for non-meaningful/missing values, never `0`).
5. **Target Positioning & Premium/Discount Drivers** (why the target deserves—or does not deserve—its relative multiple based on growth, margins, ROIC, and balance sheet).
6. **What We Could Not Verify** (any calendarization gaps, non-standard peer disclosures, or unavailable consensus NTM inputs).
