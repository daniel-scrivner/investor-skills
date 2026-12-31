---
name: reverse-dcf
description: Use when running a reverse DCF to solve for the revenue growth, operating margin, and FCF CAGR implied by a stock's current market price, comparing expectations against base rates, or generating dcf-and-reverse-dcf.xlsx. Not for peer comps tables.
license: MIT
compatibility: Portable Markdown. Optional Python 3.8+ with openpyxl to generate dcf-and-reverse-dcf.xlsx.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "1.0.0"
  date: "2026-12-31"
---

# Reverse DCF (Expectations Investing)

Instead of guessing a point-estimate target price, work backward from today's market enterprise value to see what five-year revenue growth, operating margin, and reinvestment rate the market is already pricing in — then judge whether those expectations are realistic against historical base rates.

## Step 1: Fix Inputs from Primary Filings

- **Base-year GAAP financials:** Latest 10-K/20-F revenue, EBIT, cash tax rate, CapEx, D&A, working capital, net debt, and diluted shares.
- **Current market price:** State exact price, currency, and as-of date.
- **Horizon cap:** Cap explicit forecasts at **five years**; use a conservative terminal growth rate (at or below long-run nominal GDP, typically 2%–3.5%) and a reasoned WACC range.

## Step 2: Solve for Implied Expectations & Generate Workbook

```bash
python3 scripts/build_dcf_xlsx.py --out dcf-and-reverse-dcf.xlsx
```

The script generates a formula-driven workbook (`dcf-and-reverse-dcf.xlsx`) with:
- 5-year FCFF DCF projection,
- Reverse DCF bridge solving for the Year-5 FCFF and 5-year FCFF CAGR required to match today's market EV,
- 5x5 WACC-vs-Terminal-Growth sensitivity grid.

Recalculate with LibreOffice and audit with `audit-a-model` before sharing.

## Step 3: Base-Rate Reality Check

Compare the market-implied 5-year revenue CAGR and steady-state EBIT margin against:
1. The company's own trailing 5-year GAAP track record,
2. Industry base rates for firms of comparable size and maturity,
3. Specific operational bottlenecks (TAM saturation, pricing power, capital intensity, SBC dilution).

## Output Structure

1. **Expectations Verdict (Answer First):** One to two sentences stating what the current price implies and whether those hurdles look low, fair, or demanding.
2. **Implied-Expectations Bridge (`[reported]` / `[calculated]`):** Current EV, PV of 5-year FCFF, implied Year-5 FCFF, implied 5-year FCFF CAGR, and 5x5 sensitivity summary.
3. **Base-Rate Comparison & Unmitigated Risks (`[inferred]`):** Where the market could be right or wrong.
4. **What We Could Not Verify:** Private-market comparables, management long-term targets, or unmodeled M&A.

## Shared Rules

<!-- partial:gaap-first -->
**GAAP/IFRS first.** Lead with reported GAAP or IFRS figures before any non-GAAP or adjusted metric. Show adjusted figures beside GAAP, never instead of them, and name the adjustments.
<!-- /partial -->

<!-- partial:claim-labels -->
**Claim labels.** Separate and label material claims as `[reported]`, `[calculated]`, `[inferred]`, `[forecast]`, or `[opinion]`. Show formulas and inputs for calculated figures. Never turn correlation or sequence into causation without a source or an explicit `[inferred]` label.
<!-- /partial -->

<!-- partial:citations-and-unverified-box -->
**Citations and gaps.** Give every material number its fiscal period, filing or source, and as-of date. Report missing values as `n/a` with a reason; never coerce missing data to zero. For third-party figures checked against primary filings: within 1% agrees, 1% to 5% disagrees (show both), and above 5% is flagged at the top. End every research output with a visible **What we could not verify** box listing unread sources, unchecked figures, stale data, and open questions.
<!-- /partial -->

<!-- partial:no-investment-advice -->
**Not investment advice.** This skill is a research tool, not investment advice. It does not recommend buying, selling, or holding any security, set price targets, or give personalized allocation advice. A human must review primary filings and sign off before relying on any output.
<!-- /partial -->
