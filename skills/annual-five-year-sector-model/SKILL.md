---
name: annual-five-year-sector-model
description: Build an annual bottom-up five-year expected-return model across sectors in Excel, with per-company IRRs, sector roll-ups and a market aggregate. Inspired by David Giroux's public talks; not his model.
license: MIT
compatibility: Python 3.8+ with openpyxl 3.1+ (pip install openpyxl) to generate the workbook; --help works without it. LibreOffice is optional for generation but required for baseline-compliant recalculation and delivery. Horizon fixed at 5 years.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "1.0.1"
  date: "2026-12-31"
---

# Annual Five-Year Sector Model

Build a once-a-year, bottom-up workbook (`five-year-sector-model.xlsx`) that estimates a five-year expected annual return (IRR) for each company, rolls companies up by sector, ranks sectors and companies, and aggregates to a bottom-up market expected return.

**Credit and scope.** Inspired by public descriptions by David Giroux (T. Rowe Price Capital Appreciation) of his team's annual bottom-up review. This is an independent teaching template built from those public descriptions; it is **not** his proprietary model, spreadsheet or process, and it is not endorsed by him or T. Rowe Price. Paraphrase him; quote only short attributed excerpts with show, date and timestamp (see `references/method-and-sources.md`).

**Which five-year skill?** Use this skill for a *cross-company, cross-sector* expected-return comparison and market aggregate. Use `build-five-year-forecast` for *one company's* operating forecast (driver tree, statements, ROIC, scenario fan). The two combine: use the operating forecast to inform growth assumptions; derive year-5 diluted EPS separately and justify the exit P/E independently.

## When to Use
- The user wants an annual bottom-up view of expected five-year returns by company and sector.
- The user wants to compare a company's expected return with its sector and with the market.
- Not for trading instructions, buy/sell/hold calls, position sizing or price targets. Output is research.

## Run the Generator

```bash
python3 scripts/five_year_sector_xlsx.py --out five-year-sector-model.xlsx
```

The generator writes the workbook plus a sidecar `five-year-sector-model.manifest.json`. The default workbook holds **EXAMPLE** placeholder companies only.

## Workflow
1. **Set scope.** Record the as-of date, base fiscal year and horizon (5 years). Choose sectors and companies. Default: S&P 500 sectors. The `Drivers` treatment column records Giroux's public convention (utilities, energy and real estate reviewed together as sectors, other companies individually) as an informational label; the template still models each company individually and rolls it up by sector.
2. **Pull inputs.** From SEC XBRL company facts: GAAP diluted EPS, dividends per share, FCF per share = (operating cash flow - capital expenditure) / diluted weighted-average shares, diluted weighted shares. Price at the valuation-date close (the valuation date on `Cover` is the XIRR start date). Index weights from the index provider. Record period and as-of date for every input on `Sources` and in a cell comment. Lead with GAAP; if a normalized EPS is used, show both.
3. **Set assumptions.** For each company: EPS CAGR to year 5, exit P/E justified by its own history, DPS CAGR, FCF CAGR, exit P/FCF. Build conservatively (Giroux describes building to about the 40th percentile). Label every assumption `[forecast]` or `[opinion]`.
4. **Compute.** Year-5 price = year-5 EPS x exit P/E. Expected IRR = XIRR of [-price, DPS1..DPS4, DPS5 + year-5 price]. Also compute the FCF-basis IRR where FCF is meaningful (not for banks or insurers). Decomposition: EPS growth + starting dividend yield + annualized multiple change (an approximation).
5. **Scenarios.** Apply the sector bear and bull deltas on `Drivers` to EPS growth and exit multiple; the same EPS-growth delta shifts DPS CAGR, floored at `MIN_GROWTH`. Recompute IRR. Set the `CASE_SELECTOR` on `Drivers` (1 = Bear, 2 = Base, 3 = Bull) to drive the `CHOOSE`-based selected-case weighted IRR.
6. **Roll up.** Sector median and weight-averaged IRR, sector rank, top company per sector. Market aggregate: weight-averaged expected IRR, aggregate P/E, growth, yield and multiple change.
7. **Rank.** Order companies by base expected IRR, with bear and bull ranges.
8. **Check.** Recalculate with headless LibreOffice (required for baseline-compliant delivery), confirm `Checks!C4` (`ALL_CHECKS_PASS`) is TRUE, and run `audit-a-model`. Fix failures before delivery.
9. **Report.** Label each figure `[reported]`, `[calculated]`, `[inferred]`, `[forecast]` or `[opinion]`. Include a "What we could not verify" box. No buy/sell advice.

## Workbook Layout (BASELINE_STANDARD v1.0)
`Cover` -> `Sources` (one row per input: value, period, as-of date, source, form/accession, XBRL tag, URL; plus method sources) -> `Drivers` (sector treatment, bear/bull deltas, named guardrails `MIN_EXIT_PE`, `MIN_GROWTH`, and `CASE_SELECTOR` with `CHOOSE`-driven selected-case output) -> `CompanyModel`, `SectorRollup`, `Ranking`, `Scenarios`, `MarketAggregate`, `CashFlows` (XIRR schedules) -> `Checks` (ten checks rolling up to `ALL_CHECKS_PASS`). Named outputs: `MARKET_EXPECTED_IRR`, `MARKET_MEDIAN_IRR`, `BEST_SECTOR`, `WEAKEST_SECTOR`, `HorizonYears`. Template to download: https://www.danielscrivner.com/assets/skills/templates/five-year-sector-model.xlsx

**Template gate:** Replace every EXAMPLE input and `Sources` row with verified primary-filing data, recalculate, and re-audit before delivery. Never present EXAMPLE values as reported facts or invent missing figures. Known EXAMPLE quirk: utility FCF per share is low relative to price, so utility FCF-basis IRRs are negative; illustrative only.

## References
- `references/method-and-sources.md`: public sources, short attributed quotes with timestamps, reconstructed process, and what could not be verified.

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
<!-- partial:no-investment-advice -->
**Not investment advice.** This skill is a research tool, not investment advice. It does not recommend buying, selling, or holding any security, set price targets, or give personalized allocation advice. A human must review primary filings and sign off before relying on any output.
<!-- /partial -->
