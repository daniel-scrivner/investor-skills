---
name: model-from-filings
description: Use when building a 5-year GAAP historicals Excel workbook (historicals-from-filings.xlsx) from primary SEC filings or structured XBRL fixtures with tag provenance, dynamic margin/FCF/ROIC formulas, and institutional formatting. Not for 3-statement forecasts.
license: MIT
compatibility: Python 3.8+ with optional openpyxl (pip install openpyxl). Optional LibreOffice for formula recalculation.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "2.0.1"
  date: "2026-12-31"
---

# Model from Filings

Build a clean, auditable five-year GAAP historicals Excel workbook (`historicals-from-filings.xlsx`) directly from primary filing data, tagging every input row with its XBRL provenance and computing every derived metric with live Excel formulas.

## Step 1: Extract Filing Inputs & Generate Workbook

Take five years of GAAP actuals from the filings and write them to a JSON file in this shape, in millions, with one value for each period in every row. The figures here only show the shape. The output of `company-first-look --json` has another shape and cannot be passed in as it is: copy the figures over, and look up in the filing the ones it does not give, such as operating expenses.

```json
{
  "company": "Example Co", "ticker": "EXMP", "currency": "USD",
  "source": "Form 10-K, accession number and address", "date": "2026-10-07",
  "periods": ["FY2025A", "FY2026A"],
  "rows": {
    "Revenue": [100, 110], "Cost of Revenue": [60, 65], "Operating Expenses": [20, 22], "Net Income": [15, 17],
    "Operating Cash Flow": [18, 20], "Capital Expenditures": [5, 6], "Cash & Equivalents": [10, 12],
    "Total Debt": [8, 7], "Shareholders Equity": [50, 60]
  },
  "tags": { "Revenue": "us-gaap:Revenues", "Net Income": "us-gaap:NetIncomeLoss" }
}
```

```bash
python3 scripts/historicals_xlsx.py --fixture company-facts.json --out historicals-from-filings.xlsx
```

`source`, `date` (the filing date) and `tags` are what the `Sources` tab shows. Leave out what you do not have: the workbook then says that none was given.

Without `--fixture` the program stops. To see the layout only, pass `--sample`: that workbook holds invented sample figures and says so on every tab.

## Step 2: Recalculate & Audit

```bash
libreoffice --headless --convert-to xlsx --outdir /tmp historicals-from-filings.xlsx
python3 scripts/audit_model.py /tmp/historicals-from-filings.xlsx
```

## Workbook Architecture

- **Blue inputs:** Revenue, Cost of Revenue, Operating Expenses, Net Income, Operating Cash Flow, CapEx, Cash, Total Debt, and Shareholders' Equity, each paired with its XBRL tag in Column B.
- **Black live formulas:** YoY Revenue Growth, Gross Profit & Gross Margin, EBIT & Operating Margin, Net Margin, FCF & FCF Margin, Net Debt, Invested Capital, Pre-Tax ROIC, and ROE.
- Follow `model-formatting-standard` for all edits.

## Shared Rules

<!-- partial:model-formatting-standard -->
### Modeling Baseline Standard (v1.0)
Follow `model-formatting-standard` (FAST + Wall Street visual standard):
- **Tab flow:** `Cover` -> `Sources` (filing provenance ledger) -> `Drivers` (Bear/Base/Bull + `CHOOSE`) -> Statement/Valuation tabs (100% formulas in calc cells) -> `Checks` (rolling up to named range `ALL_CHECKS_PASS`).
- **Styling:** Arial 10pt; Blue `#0000FF` inputs, Black `#000000` same-sheet formulas, Green `#008000` cross-sheet links; navy `#1F4E79` banners, slate `#D9E1F2` subtotals, grey `#F2F2F2` totals/checks; explicit units in every sheet header.
- **Integrity:** Beginning-of-period debt interest (zero circularity), formula-only sensitivity grids (no `TABLE()`), cell-level SEC filing comments, Named Ranges + sidecar `manifest.json`, 5-year forecast cap, and mandatory LibreOffice recalculation + `audit-a-model` verification before delivery.
<!-- /partial -->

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


**Template Gate:** `--sample` generates invented sample financials only. Replace every sample input and source entry with verified primary-filing data (and insert a `Drivers` tab after `Sources` when expanding to a forecast) before analysis or delivery.
