---
name: valuation-methods
description: Use when valuing a public company with FCFF/FCFE DCF, WACC, reverse DCF, owner earnings, NAV/SOTP, or relative multiples (EV/EBITDA, EV/EBIT, P/E, P/FCF). Enforces price-blind business assessment first. Not for buy/sell advice.
license: MIT
metadata:
  version: "1.1.0"
  category: reference
  date: "2026-12-31"
---

# Valuation Methods Playbook

Use this skill whenever estimating intrinsic value, building a DCF or Reverse DCF, running a peer comps valuation, or valuing a bank, insurer, REIT, BDC, or holding company.

## Core Valuation Principles

1. **Valuation vs. Pricing.** Intrinsic valuation estimates what an asset is worth from its future cash flows, growth, and risk (DCF, Owner Earnings, NAV). Pricing compares what the market currently pays for similar assets (EV/EBITDA, P/E, P/B comps). Never confuse a low multiple with intrinsic cheapness.
2. **Strict Basis Matching.**
   - **Firm valuation:** Discount **FCFF** at **WACC** → yields Enterprise Value → subtract Net Debt, Preferred, Minority Interest (add non-operating assets) → divide by Diluted Shares for Equity Value per Share.
   - **Equity valuation:** Discount **FCFE** (or Dividends) at **Cost of Equity (`k_e`)** → yields Equity Value directly.
   - Never discount FCFE at WACC or FCFF at `k_e`.
3. **Growth Must Be Paid For.** Expected operating-profit growth equals `Reinvestment Rate × Return on New Invested Capital (ROIIC)`. Any model projecting high growth with near-zero reinvestment or perpetually rising ROIC violates economic gravity—check reinvestment consistency explicitly.
4. **Five-Year Explicit Horizon Discipline.** Explicit operating forecasts beyond 5 years rarely add precision; cap detailed explicit assumptions at 5 years (or state clearly why a longer fade is required) and pressure-test terminal value ruthlessly.
5. **Invert with Reverse DCF.** Before trusting your own DCF, solve for the growth, margin, or fade period implied by *today's market price* and compare those implied assumptions against industry base rates.
6. **Margin of Safety.** `Margin of Safety = (Conservative Intrinsic Value − Market Price) / Conservative Intrinsic Value`. Demand a wider margin of safety when leverage, cyclicality, or governance risk is elevated.

## Reference Map (Load Only What You Need)

- **`references/dcf-and-wacc.md`** — Step-by-step FCFF & FCFE DCF construction, market-value WACC, CAPM cost of equity, terminal value (Gordon Growth vs. Exit Multiple), growth-reinvestment consistency check, and sensitivity tables.
- **`references/reverse-dcf-and-expectations.md`** — Solving for market-implied revenue growth, operating margin, or competitive-advantage fade; base-rate sanity checks; two-variable iso-value grids.
- **`references/owner-earnings-and-nav.md`** — Buffett Owner Earnings (separating maintenance vs. growth capex), Sum-of-the-Parts (SOTP) & NAV builds, holding-company discounts, economic goodwill, and insurance float valuation.
- **`references/relative-valuation-and-sector-models.md`** — Normalized peer comps methodology, multiple-to-fundamentals links (`P/B vs ROE`, `EV/IC vs ROIC`, `EV/Sales vs Margin`), and sector valuation rules (Banks, Insurers, REITs, BDCs, Cyclicals, Serial Acquirers).

## Price-Blind Business Assessment First

Before looking at the current stock price or market multiple, write a short business-quality assessment: unit economics, moat durability, reinvestment runway, balance-sheet resilience, and normalized five-year cash-flow range. Only after fixing those assumptions should you compare implied value against the current market price.

## Consensus Attribution, Ranked Risks & Excel Output

When referencing street consensus estimates, name the source and as-of date (never cite unsourced "consensus"). Rank key valuation risks by dollar impact on intrinsic value. For formula-driven Excel DCF and Reverse DCF workbooks (`dcf-and-reverse-dcf.xlsx`), pair this skill with `reverse-dcf`, `model-formatting-standard`, and `audit-a-model`.

## Shared Rules

<!-- partial:gaap-first -->
**GAAP/IFRS first.** Lead with reported GAAP or IFRS figures before any non-GAAP or adjusted metric. Show adjusted figures beside GAAP, never instead of them, and name the adjustments.
<!-- /partial -->

<!-- partial:claim-labels -->
**Claim labels.** Separate and label material claims as `[reported]`, `[calculated]`, `[inferred]`, `[forecast]`, or `[opinion]`. Show formulas and inputs for calculated figures. Never turn correlation or sequence into causation without a source or an explicit `[inferred]` label.
<!-- /partial -->

<!-- partial:no-investment-advice -->
**Not investment advice.** This skill is a research tool, not investment advice. It does not recommend buying, selling, or holding any security, set price targets, or give personalized allocation advice. A human must review primary filings and sign off before relying on any output.
<!-- /partial -->
