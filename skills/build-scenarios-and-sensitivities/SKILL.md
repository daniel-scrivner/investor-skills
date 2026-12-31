---
name: build-scenarios-and-sensitivities
description: Build Excel scenario selectors (Bear/Base/Bull CHOOSE), formula sensitivity grids, and tornado charts to BASELINE_STANDARD. Use when testing valuation sensitivity or comparing cases.
license: MIT
compatibility: Python 3.8+ with optional openpyxl (pip install openpyxl). Optional LibreOffice for recalculation.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "1.0.1"
  date: "2026-12-31"
---

# Build Scenarios and Sensitivities

Generate a `BASELINE_STANDARD` v1.0 scenario and sensitivity workbook (`scenarios-and-sensitivities.xlsx`) with a `CHOOSE` case selector, explicit formula-only 2D sensitivity matrices (never `TABLE()`), a tornado driver-impact ranking, and automated `Checks`.

## Run the Generator

```bash
python3 scripts/scenarios_xlsx.py --out scenarios-and-sensitivities.xlsx
```

**The generator takes no company data.** The workbook holds invented sample figures, labeled as such on every tab, until you replace them.

Every scenario output is labeled `[forecast]` and emits a sidecar `.manifest.json`. Audit with `audit-a-model` before delivery.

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
