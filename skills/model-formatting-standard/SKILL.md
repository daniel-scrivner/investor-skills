---
name: model-formatting-standard
description: Use when formatting, styling, or setting conventions for any institutional Excel financial model — color coding (blue inputs, black formulas, green cross-sheet links), dynamic formulas only, units/currency headers, sign conventions, and LibreOffice recalculation. Not for data fetching.
license: MIT
compatibility: Portable Markdown. Applies to openpyxl / Excel (.xlsx) workbooks.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "1.0.0"
  date: "2026-12-31"
---

# Model Formatting Standard

Institutional Excel formatting and formula-hygiene standard for every workbook produced or audited by `investor-skills`.

## Color-Coding Rules (Mandatory)

| Font color | Hex | Meaning |
|---|---|---|
| **Blue** | `#0000FF` | Hardcoded historical actuals or editable forecast assumptions/inputs |
| **Black** | `#000000` | Same-sheet formulas and calculated subtotals |
| **Green** | `#008000` | Cross-sheet links pulling from another tab in the same workbook |
| **Red** | `#CC0000` | External workbook links, audit warnings, or out-of-balance alerts |

## Formula & Structure Rules

1. **Zero hardcoded derived cells:** Every subtotal, margin, growth rate, FCF, EV, multiple, and sensitivity cell must be a live Excel formula (`=...`).
2. **Explicit units & currency:** Every sheet must display the reporting currency and unit scale (for example `Units: USD millions`) in rows 1–3.
3. **Consistent sign & number formats:** Currency `#,##0.0`, per-share `$#,##0.00`, percentages `0.0%`, multiples `0.0x`. Never mix minus signs and parentheses inconsistently.
4. **Five-year forecast cap:** Cap explicit operating projections at five years.
5. **Explicit checks:** Every 3-statement model must include a visible `Balance Check (Assets - L&E)` row equal to `0.00` in every period.
6. **Recalculate & audit before delivery:** Always recalculate formulas (for example `libreoffice --headless --convert-to xlsx`) and run `audit-a-model` to confirm zero `#REF!`, `#DIV/0!`, `#VALUE!`, `#NAME?`, or `#N/A` errors.

## Shared Rules

<!-- partial:gaap-first -->
**GAAP/IFRS first.** Lead with reported GAAP or IFRS figures before any non-GAAP or adjusted metric. Show adjusted figures beside GAAP, never instead of them, and name the adjustments.
<!-- /partial -->

<!-- partial:no-investment-advice -->
**Not investment advice.** This skill is a research tool, not investment advice. It does not recommend buying, selling, or holding any security, set price targets, or give personalized allocation advice. A human must review primary filings and sign off before relying on any output.
<!-- /partial -->
