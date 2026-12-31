---
name: financial-ratios
description: Use when computing, verifying, or interpreting public-equity financial ratios, XBRL tag formulas, ROIC, enterprise value, FCF yield, or sector metrics for banks, REITs, insurers, and SaaS. Not for pulling live SEC filings.
license: MIT
metadata:
  version: "1.0.0"
  category: reference
  date: "2026-12-31"
---

# Financial Ratios & Formulas Reference

Use this skill whenever you compute, audit, or explain a financial ratio from an SEC filing (10-K, 10-Q, 20-F, 8-K) or IFRS annual report. It enforces consistent numerator/denominator matching, GAAP/IFRS primary definitions, XBRL tag mapping, and sector rules so ratios are never silently distorted.

## Non-Negotiable Calculation Rules

1. **Never mix firm and equity bases.** Enterprise Value (EV) pairs only with pre-interest, all-capital flows (Revenue, EBITDA, EBIT, NOPAT, FCFF, Invested Capital). Market Cap (or Share Price) pairs only with post-interest, equity-holder flows (Net Income, EPS, Book Value, FCFE). Never divide levered FCF (`CFO - CapEx`) by EV.
2. **GAAP / IFRS first.** Always compute from reported GAAP/IFRS statements first. Show non-GAAP / adjusted figures only beside GAAP and labeled with the exact adjustments.
3. **Time-period alignment.**
   - **LTM (TTM):** Sum of the last four standalone three-month quarters—never confuse YTD with a quarter.
   - **Flow / Stock ratios (ROIC, ROE, ROA, Turnover):** Use **average** balance-sheet denominators `(Beginning + Ending) / 2` over the flow period, never ending balance alone.
   - **FX conversion:** Convert flows at the period-average rate and balance-sheet stocks at the period-end rate.
4. **Missing is never zero.** If an input is absent or a denominator is zero/negative (e.g., negative EPS for P/E, negative invested capital for ROIC), output `n/a` or `n/m` with the reason. Never coerce missing values to `0`.
5. **Stock-based compensation (SBC).** Report FCF both as reported and **SBC-adjusted** (`FCF - SBC`). Use SBC-adjusted FCF for valuation whenever SBC exceeds 5% of revenue.
6. **Tax-rate rule for NOPAT / ROIC / FCFF.** Use the reported effective tax rate (`Income Tax Expense / Pretax Income`) only when pretax income is positive and the rate is between 0% and 40%. Otherwise use the issuer's home statutory rate (U.S.: 21% federal plus material state) and label it `statutory`.
7. **Operating leases.** Exclude operating lease liabilities from Debt and EV by default; include them only when EBITDA is shown pre-rent (IFRS 16 / EBITDAR) and state the convention explicitly.
8. **Restricted cash.** Never subtract restricted cash when computing Net Debt or Enterprise Value.
9. **Third-party tolerance check.** When comparing a data-provider figure against the primary filing: within 1% = agree; 1–5% = disagree (show both); >5% = material discrepancy (flag at the top).

## Reference Map (Load Only What You Need)

Read the specific reference file for the ratio family you are working on:

- **`references/valuation-multiples.md`** — 14 entries: Market Cap, Enterprise Value (EV), Net Asset Value (NAV), P/E, Forward P/E, PEG, EV/EBITDA, EV/EBIT, EV/Sales, EV/FCF, EV/Invested Capital, Price/Book (P/B), Price/Tangible Book (P/TBV), Price/Sales (P/S).
- **`references/profitability-and-returns.md`** — 12 entries: Gross Margin, Operating (EBIT) Margin, EBITDA Margin, Net Margin, Operating-to-Gross Margin Ratio, ROE, DuPont ROE Decomposition, ROA, ROIC, Incremental ROIC (ROIIC), ROIC − WACC Spread & Economic Profit (EVA), ROCE.
- **`references/cash-flow-and-capital-allocation.md`** — 11 entries: Operating Cash Flow (CFO), Free Cash Flow to Equity (FCFE Proxy), Free Cash Flow to Firm (FCFF), SBC-Adjusted FCF, Owner Earnings, FCF Yield (Equity & Firm), FCF Conversion, Earnings Yield, Dividend Yield & Payout Ratio, Buyback Yield & Net Dilution, Shareholder Yield.
- **`references/leverage-liquidity-and-efficiency.md`** — 12 entries: Total Debt & Net Debt, Net Debt / EBITDA, Debt-to-Equity, Interest Coverage, Fixed-Charge Coverage, Current Ratio, Quick Ratio, Net Working Capital (NWC), Asset Turnover, Inventory Turnover & DIO, Receivables Turnover & DSO, Cash Conversion Cycle (CCC) & DPO.
- **`references/quality-scores-and-per-share.md`** — 10 entries: Diluted EPS, Book Value & Tangible Book Value per Share, Revenue CAGR, Effective Tax Rate, Income Quality (CFO / Net Income), Sloan Accrual Ratio, Piotroski F-Score, Altman Z-Score, Graham Number & NCAV, Revenue & Operating Profit per Employee.
- **`references/sector-and-unit-economics.md`** — 9 entries: Banks (CET1, NIM, ROTE, Efficiency Ratio), Insurers (Combined Ratio & Float), REITs (FFO, AFFO & Debt/EBITDAre), BDCs (Price/NAV, NII Yield, Non-Accruals), SaaS & Platforms (Rule of 40, NRR, Magic Number, LTV/CAC), plus Equity Beta & Market Liquidity (ADV / Float).

## Output Checklist

Whenever presenting computed ratios in an analysis:
- State the **filing source and period** (e.g., `FY2025 10-K, ended Dec 31, 2025`; `LTM through Q3 2026 10-Q`).
- State the **share-price as-of date** for any market-price multiple.
- Show the **exact components** for EV, Net Debt, FCF, and Invested Capital when they drive a valuation conclusion.
- Flag any **sector rule override** (e.g., do not show EV/EBITDA for banks or insurers; use P/TBV, ROTE, CET1, or Combined Ratio instead).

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
