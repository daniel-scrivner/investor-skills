---
name: company-primer
description: Build a primary-filing-first institutional company primer from a public company's latest Form 10-K, 10-Q, 8-K, and DEF 14A proxy statement. Covers business model, unit economics, moat, 6–24 month catalysts, pre-mortem risks, balance sheet resilience, implied-expectations valuation, and what could not be verified.
version: 1.0.0
license: MIT
---

# Company Primer

Use this skill when an investor asks for a structured, deep first look at a public company ("give me a primer on X", "research X from its 10-K", "build an initiation brief on X"). Do **not** use it for one-off factual lookups (e.g., "what is Apple's market cap?").

---

## Non-Negotiables

1. **Primary filings first.** Start from the latest Form 10-K, subsequent Form 10-Q(s), material Form 8-K(s), and latest DEF 14A proxy statement (or home-regulator annual/interim reports for non-U.S. issuers). Use earnings transcripts and investor decks only as secondary context.
2. **GAAP/IFRS before non-GAAP.** Always report GAAP revenue, operating income, net income, diluted EPS, and operating cash flow before any adjusted figures. State the exact formula for free cash flow (e.g., `Operating Cash Flow − CapEx`) and disclose stock-based compensation (SBC) alongside it.
3. **Every number carries its period, unit, currency, and source.** Never write an undated figure or collapse fiscal periods with filing dates.
4. **Separate claim classes.** Visibly distinguish **Reported** facts, **Calculated** ratios, **Inferred** conclusions, and **Scenarios**.
5. **5-year horizon discipline.** Base track-record judgments primarily on the last 5 fiscal years (use older history only as a downturn-durability check) and cap forward-looking scenarios at 5 years.
6. **Honest gaps.** End every primer with a **"What we could not verify"** box listing any missing segment detail, undisclosed KPI, or paywalled source. Never fabricate or interpolate undisclosed numbers.
7. **No investment advice.** Do not issue buy/sell/hold recommendations or target prices.

---

## Inputs (Use Defaults If Omitted)

- **Company:** Ticker + exchange (or legal name / CIK).
- **Lens:** Default to long-term public-equity owner (3–5 year horizon).
- **Scope:** Default to consolidated business plus major reporting segments.

---

## Workflow (Order Matters)

### Step 1: Primary Data Collection
Pull from SEC EDGAR (or the issuer's home regulator):
1. **Latest Form 10-K:** Item 1 (Business), Item 1A (Risk Factors), Item 7 (MD&A), Item 8 (Consolidated Financial Statements + Segment, Revenue, Debt, Lease, Tax, and SBC footnotes).
2. **Subsequent Form 10-Q(s) & recent 8-K(s):** Check YTD trajectory, guidance updates, M&A, debt issuances, or leadership changes since the 10-K.
3. **Latest DEF 14A (Proxy):** Management tenure, executive compensation incentives (what KPIs get paid?), insider ownership, dual-class voting, and board independence.
4. **Current market snapshot:** Share price (with exact date/time), diluted share count (from latest 10-Q cover + diluted weighted-average shares + convertibles/options), market cap, cash/short-term investments, total debt + leases, and enterprise value (EV).

### Step 2: Core Analysis (Answer Six Questions)
1. **Business model & unit economics:** What does the company sell, to whom, how is it priced, and why do customers buy it? Break down revenue and operating profit by segment and geography. Highlight recurring vs. transactional revenue, customer concentration (>10% customers), and gross/operating/FCF margin drivers.
2. **Moat & competition:** Identify the specific source of durability (switching costs, network effects, scale economies, intangible IP/regulation, cost advantage) and test it against 3–5 real operating competitors (not just proxy-statement peers). State where the moat is strengthening vs. eroding.
3. **Capital allocation & management incentives:** Over the last 5 years, how was operating cash flow deployed across organic CapEx, M&A, buybacks, dividends, and debt reduction? Compare ROIC / incremental ROIC against management's proxy bonus metrics.
4. **Balance sheet & downside resilience:** Total debt, cash, net debt / EBITDA, interest coverage, maturity wall (next 3–5 years), fixed vs. floating exposure, and covenant headroom.
5. **Next 6–24 month catalysts & setup:** What concrete, scheduled, or verifiable events could change market expectations (product cycles, capacity ramps, contract renewals, margin inflections, deleveraging, regulatory rulings)?
6. **Bear case & pre-mortem:** Imagine the stock is down 40% in 3 years—what broke? Focus on non-obvious structural failure modes (pricing power loss, technological disruption, capital intensity creep, accounting/working-capital red flags, governance).

### Step 3: Implied-Expectations Valuation Check
Before arguing fair value, reverse-engineer what the current share price implies:
- State current multiples on **GAAP** and **FCF** bases (EV/EBIT, EV/FCF, P/E, FCF yield, EV/Sales) with explicit denominators and as-of date.
- Run a simple **implied-expectations sanity check**: what 5-year revenue growth, operating margin, and reinvestment rate are required to justify today's enterprise value at an explicit discount rate (e.g., 9%–10%)? Compare those implied assumptions against the company's 5-year historical base rates.

---

## Output Format

1. **One-Sentence Thesis & Snapshot** (answer-first summary + key metrics table: Market Cap, EV, LTM Revenue, GAAP Operating Margin, FCF, Net Debt, EV/EBIT, FCF Yield — all dated and cited).
2. **Business Model & Segment Economics**
3. **Competitive Position & Moat Test**
4. **5-Year Financial & Capital Allocation Track Record** (table + concise commentary; GAAP first, SBC disclosed).
5. **Balance Sheet & Liquidity**
6. **Next 6–24 Month Catalysts**
7. **Unmitigated Risks & Bear-Case Pre-Mortem**
8. **Valuation & What's Priced In**
9. **What We Could Not Verify** (explicit bulleted list of gaps, undisclosed metrics, or unresolved questions).
