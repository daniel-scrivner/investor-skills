---
name: build-portfolio-tracker
description: Use when building a local Excel or Google Sheets portfolio tracker (portfolio-tracker.xlsx) with lots, weights, cost basis, unrealized gains, dividends, and optional GOOGLEFINANCE formulas. Zero brokerage logins. Not for advice.
license: MIT
compatibility: Python 3.8+ with optional openpyxl (pip install openpyxl). 100% local; pairs with analyze-portfolio.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "1.0.1"
  date: "2026-12-31"
---

# Build Portfolio Tracker

Generate a clean, local portfolio tracking workbook (`portfolio-tracker.xlsx`) — plus an optional Google Sheets edition (`--gsheets`) using `GOOGLEFINANCE` formulas — covering lots, market values, weights, cost basis, unrealized gains, and annual dividend income. **Zero brokerage logins, zero cloud uploads, and no trade advice.**

## Run the Generator

```bash
# Standard Excel workbook
python3 scripts/portfolio_tracker_xlsx.py --out portfolio-tracker.xlsx

# Google Sheets variant with GOOGLEFINANCE fallback formulas
python3 scripts/portfolio_tracker_xlsx.py --gsheets --out portfolio-tracker-gsheets.xlsx
```

**The generator takes no company data.** The workbook holds invented sample figures, labeled as such on every tab, until you replace them.

Pair with `analyze-portfolio` for concentration, overlap, and stress-period replays.

## Shared Rules

<!-- partial:model-formatting-standard -->
### Modeling Baseline Standard (v1.0)
Follow `model-formatting-standard` (FAST + Wall Street visual standard):
- **Tab flow:** `Cover` -> `Sources` (filing provenance ledger) -> `Drivers` (Bear/Base/Bull + `CHOOSE`) -> Statement/Valuation tabs (100% formulas in calc cells) -> `Checks` (rolling up to named range `ALL_CHECKS_PASS`).
- **Styling:** Arial 10pt; Blue `#0000FF` inputs, Black `#000000` same-sheet formulas, Green `#008000` cross-sheet links; navy `#1F4E79` banners, slate `#D9E1F2` subtotals, grey `#F2F2F2` totals/checks; explicit units in every sheet header.
- **Integrity:** Beginning-of-period debt interest (zero circularity), formula-only sensitivity grids (no `TABLE()`), cell-level SEC filing comments, Named Ranges + sidecar `manifest.json`, 5-year forecast cap, and mandatory LibreOffice recalculation + `audit-a-model` verification before delivery.
<!-- /partial -->

<!-- partial:claim-labels -->
**Claim labels.** Separate and label material claims as `[reported]`, `[calculated]`, `[inferred]`, `[forecast]`, or `[opinion]`. Show formulas and inputs for calculated figures. Never turn correlation or sequence into causation without a source or an explicit `[inferred]` label.
<!-- /partial -->

<!-- partial:no-investment-advice -->
**Not investment advice.** This skill is a research tool, not investment advice. It does not recommend buying, selling, or holding any security, set price targets, or give personalized allocation advice. A human must review primary filings and sign off before relying on any output.
<!-- /partial -->


**Template & Baseline Gate:** Sample inputs in the default template are for layout demonstration only. Replace every sample input and `Sources` entry with verified primary-filing data, insert a dedicated `Drivers` tab after `Sources` when expanding into a full forecast workbook, recalculate in LibreOffice/Excel, and re-audit with `audit-a-model` before delivery. Never present sample values as reported facts or invent missing figures.
