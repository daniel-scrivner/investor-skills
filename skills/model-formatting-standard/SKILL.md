---
name: model-formatting-standard
description: "Use when formatting or setting standards for any Excel financial model — BASELINE_STANDARD v1.0: Arial 10pt, blue/black/green fonts, navy/slate/grey fills, Cover/Sources/Drivers/Checks flow, Named Ranges, and LibreOffice recalculation. Not for SEC pulls."
license: MIT
compatibility: Portable Markdown. Shared standard for all 10 model/Excel skills.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "2.0.0"
  date: "2026-12-31"
---

# Model Formatting Standard (BASELINE_STANDARD v1.0)

Opinionated, zero-key, formula-first modeling standard for every `.xlsx` workbook built or audited by `investor-skills`.

## 1. Tab Architecture (FAST + Agent-Native)
1. **`Cover`:** Ticker, CIK, fiscal year-end, as-of date, model purpose, non-advice disclaimer.
2. **`Sources`:** Complete primary-filing ledger (metric, period, value, form, filing date, accession, XBRL tag, direct SEC EDGAR URL).
3. **`Drivers`:** Historical ratios and Bear / Base / Bull blocks feeding a single `Selected Case` column via `CHOOSE`.
4. **Statement & Valuation Tabs:** 100% live formulas in calculation cells; uniform period columns across all tabs; 5-year forecast cap.
5. **`Checks`:** Automated tie-out assertions rolling up to Named Range `ALL_CHECKS_PASS`.

## 2. Wall Street Visual Palette
- **Font:** Arial 10pt (headers bold).
- **Font colors:** Blue `#0000FF` = hardcoded input; Black `#000000` = same-sheet formula; Green `#008000` = cross-sheet link.
- **Fills:** Dark navy `#1F4E79` (white bold text) for title banners; soft slate `#D9E1F2` for subtotals/headers; pale grey `#F2F2F2` for totals/checks.
- **Number formats:** Currency `$#,##0;($#,##0);"-"`, margins/growth `0.0%`, multiples `0.0"x"`, years as text (`"FY2026A"`). State units in every sheet header.

## 3. Integrity & Agent Rules
- **Zero circularity:** Beginning-of-period debt interest by default.
- **Formula-only sensitivities:** Never use Excel `TABLE()` data tables; build 2D sensitivity grids with explicit formulas.
- **Cell-level citations & Named Ranges:** Attach filing comments to historical inputs, define Named Ranges for key outputs, and emit a sidecar `.manifest.json`.
- **Mandatory gate:** Recalculate via headless LibreOffice (`soffice --headless --convert-to xlsx`) and verify with `audit-a-model`.

## Shared Rules

<!-- partial:gaap-first -->
**GAAP/IFRS first.** Lead with reported GAAP or IFRS figures before any non-GAAP or adjusted metric. Show adjusted figures beside GAAP, never instead of them, and name the adjustments.
<!-- /partial -->

<!-- partial:no-investment-advice -->
**Not investment advice.** This skill is a research tool, not investment advice. It does not recommend buying, selling, or holding any security, set price targets, or give personalized allocation advice. A human must review primary filings and sign off before relying on any output.
<!-- /partial -->
