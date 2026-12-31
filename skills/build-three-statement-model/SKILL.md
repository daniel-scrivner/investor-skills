---
name: build-three-statement-model
description: Use when building a linked 3-statement Excel financial model (Income Statement, Balance Sheet, Cash Flow Statement, and Drivers) with a 5-year forecast cap, dynamic cross-sheet formulas, and a 0.00 Balance Sheet Check. Not for standalone peer comps.
license: MIT
compatibility: Python 3.8+ with optional openpyxl (pip install openpyxl). Optional LibreOffice for formula recalculation.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "1.0.0"
  date: "2026-12-31"
---

# Build Three-Statement Model

Generate a fully linked, four-tab institutional Excel financial model (`three-statement-model.xlsx`) covering three historical periods and a five-year explicit forecast (capped at five years).

## Step 1: Generate the Linked Workbook

```bash
python3 scripts/three_statement_xlsx.py --out three-statement-model.xlsx
```

## Step 2: Model Architecture & Integrity Rules

1. **Assumptions tab:** Editable blue forecast drivers (revenue growth, COGS %, OpEx %, D&A %, CapEx %, cash tax rate, dividend payout %).
2. **Income Statement tab:** Links directly to `Assumptions` (green links) and computes Gross Profit, EBIT, EBT, and Net Income (black formulas).
3. **Cash Flow tab:** Pulls Net Income and D&A from `Income Statement`, deducts CapEx for FCF, deducts Dividends, and outputs `Net Change in Cash`.
4. **Balance Sheet tab:** Rolls forward Cash (from `Cash Flow`), Net PP&E (`Prior + CapEx - D&A`), and Retained Earnings / Equity (`Prior + Net Income - Dividends`), with a mandatory **Balance Check (`Assets - L&E`)** equal to `0.00` in every column.

## Step 3: Recalculate & Audit

Always recalculate formulas via LibreOffice headless and run `audit-a-model` to verify zero formula errors and `0.00` balance checks across every historical and forecast period.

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
