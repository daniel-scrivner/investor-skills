---
name: valuation-methods
description: Value public equities using rigorous intrinsic and relative frameworks: FCFF/FCFE DCF, WACC, Reverse DCF (expectations investing), Owner Earnings, NAV / Sum-of-the-Parts, normalized peer comps, and sector-specific valuation models. Reconciled with canonical basis-matching and 5-year horizon discipline.
license: MIT
metadata:
  version: 0.1.0
  category: reference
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
