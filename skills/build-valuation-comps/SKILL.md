---
name: build-valuation-comps
description: Use when building a normalized, auditable comparable companies valuation table (EV/Revenue, EV/EBITDA, EV/EBIT, P/E, P/FCF) from primary filings, reconciling GAAP/IFRS leases, pensions, and share classes, or generating comps.xlsx. Not for standalone DCF modeling.
license: MIT
compatibility: Portable Markdown. Optional Python 3.8+ with openpyxl to generate comps.xlsx.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "1.0.1"
  date: "2026-12-31"
---

# Build Valuation Comps

Build a disciplined, apples-to-apples public comparable companies table from primary filings — and optionally export a dynamic, formula-driven Excel workbook (`comps.xlsx`).

## Step 1: Peer Selection & Exclusion Discipline

- Select 4–8 true economic peers (matching business model, end-market drivers, and capital intensity — not just GICS sector codes).
- Document every rejected candidate with an explicit **exclusion code** (e.g., `SCALE`, `BUSINESS_MIX`, `DISTRESS`, `M&A_DISTORTION`).

## Step 2: GAAP / IFRS Normalization Rules

Before computing any multiple, align every peer on the same basis:

1. **Enterprise Value (EV):** `Market Cap (diluted, all share classes) + Total Debt + Preferred + Minority Interest - Unrestricted Cash & Marketable Securities`.
2. **Leases (ASC 842 vs. IFRS 16):** Either include operating-lease liabilities in EV and add back lease depreciation/interest to EBITDA across ALL peers, or exclude operating-lease liabilities from EV and use EBITDAR/EBIT consistently — never mix US GAAP and IFRS 16 peers without adjustment.
3. **Unfunded pensions & multi-class shares:** Add tax-effected unfunded defined-benefit pension obligations to EV where material; include all voting/non-voting share classes and ADR ratios in Market Cap.
4. **Calendarization & currency:** Align LTM or NTM periods to a common calendar window and convert to a single reporting currency with an explicit FX date.

## Step 3: Generate `comps.xlsx` (Optional)

```bash
python3 scripts/build_comps_xlsx.py --out comps.xlsx
```

**The generator takes no company data.** The workbook holds invented sample figures, labeled as such on every tab, until you replace them.

Follow `model-formatting-standard` (blue inputs, black dynamic formulas, explicit units/currency) and verify the workbook with `audit-a-model`.

## Output Structure

1. **Relative Valuation Verdict (Answer First):** Target's multiple vs. peer median and IQR, plus why a premium or discount is or is not warranted.
2. **Normalized Comps Table (`[reported]` / `[calculated]`):** Market Cap, Net Debt, EV, EV/Rev, EV/EBITDA, EV/EBIT, P/E, P/FCF, FCF Yield, plus Peer Median, Peer Average, and Target Spread.
3. **Normalization Notes & Exclusion Log:** Exact lease, pension, currency, and share-class adjustments.
4. **What We Could Not Verify:** Private peers, missing NTM consensus estimates, or stale share counts.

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


**Template & Baseline Gate:** Sample inputs in the default template are for layout demonstration only. Replace every sample input and `Sources` entry with verified primary-filing data, insert a dedicated `Drivers` tab after `Sources` when expanding into a full forecast workbook, recalculate in LibreOffice/Excel, and re-audit with `audit-a-model` before delivery. Never present sample values as reported facts or invent missing figures.
