### Modeling Baseline Standard (v1.0)
Follow `model-formatting-standard` (FAST + Wall Street visual standard):
- **Tab flow:** `Cover` -> `Sources` (filing provenance ledger) -> `Drivers` (Bear/Base/Bull + `CHOOSE`) -> Statement/Valuation tabs (100% formulas in calc cells) -> `Checks` (rolling up to named range `ALL_CHECKS_PASS`).
- **Styling:** Arial 10pt; Blue `#0000FF` inputs, Black `#000000` same-sheet formulas, Green `#008000` cross-sheet links; navy `#1F4E79` banners, slate `#D9E1F2` subtotals, grey `#F2F2F2` totals/checks; explicit units in every sheet header.
- **Integrity:** Beginning-of-period debt interest (zero circularity), formula-only sensitivity grids (no `TABLE()`), cell-level SEC filing comments, Named Ranges + sidecar `manifest.json`, 5-year forecast cap, and mandatory LibreOffice recalculation + `audit-a-model` verification before delivery.
