---
name: reverse-dcf
description: Use when running a live SEC XBRL DCF and Reverse DCF (dcf-and-reverse-dcf.xlsx) to solve for market-implied 5-year FCF CAGR, WACC, Gordon Growth vs. Exit Multiple cross-check, and 5x5 sensitivity grid. Not for peer comps.
license: MIT
compatibility: Python 3.8+ with optional openpyxl and LibreOffice. Fetches SEC EDGAR XBRL with user-supplied User-Agent.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "2.0.1"
  date: "2026-12-31"
---

# Reverse DCF & FCFF Valuation

Pull primary SEC EDGAR XBRL financials and build a seven-tab `BASELINE_STANDARD` v1.0 DCF + Reverse DCF workbook (`Cover`, `Sources`, `Drivers`, `WACC`, `DCF`, `ReverseDCF`, `Checks`) that solves for the 5-year FCF CAGR implied by today's market price and compares it directly against historical FCF CAGR.

## Run the Generator

```bash
python3 scripts/build_dcf_xlsx.py COST --price 920 --price-date 2026-12-31 --user-agent "Name you@example.com" -o dcf-and-reverse-dcf.xlsx
```

Decline to solve when base-year FCF is negative or inputs are not meaningful, and explain why. Shows implied assumptions only — never a price target.

## Shared Rules

<!-- partial:sec-user-agent -->
## SEC fair access
SEC EDGAR requires a real `User-Agent` identifying you (`Name you@example.com`) on every live request. Pass `--user-agent "Name you@example.com"` or set `SEC_USER_AGENT` (for `read-a-13f`, pass `--who` and `--contact` per its usage instructions). Never use a placeholder email or bypass SEC rate limits; wait and retry manually if SEC returns HTTP 429 or 503.
<!-- /partial -->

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
