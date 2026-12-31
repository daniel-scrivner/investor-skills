---
name: audit-a-model
description: Use when auditing any Excel financial model (.xlsx) for formula errors (#REF!, #DIV/0!, #VALUE!, #NAME?, #N/A), hardcoded numbers inside formula rows, broken balance-sheet checks, missing unit/currency headers, or zero-formula static tables. Not for drafting prose memos.
license: MIT
compatibility: Python 3.8+ with optional openpyxl (pip install openpyxl). Runs 100% offline.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "2.0.0"
  date: "2026-12-31"
---

# Audit a Model

Run an independent, automated integrity audit on any `.xlsx` financial model before using its outputs in a memo or delivering it to a reader.

## Step 1: Recalculate & Run the Auditor

If the workbook was just generated programmatically, recalculate cached values first (for example via LibreOffice headless), then run:

```bash
python3 scripts/audit_model.py path/to/model.xlsx
```

## What the Auditor Checks

0. **ALL_CHECKS_PASS (Critical):** Verifies `Checks!C4` (`ALL_CHECKS_PASS`) is `TRUE` and rejects forbidden `TABLE()` data tables.
1. **Formula errors (Critical):** Flags every `#REF!`, `#DIV/0!`, `#VALUE!`, `#NAME?`, `#N/A`, `#NUM!`, or `#NULL!` cell across all tabs.
2. **Balance-sheet tie-out (Critical):** Checks any row labeled `Balance Check` and fails if any period deviates from `0.00` by more than `0.01`.
3. **Static workbook check (Critical):** Fails if the workbook contains zero live Excel formulas.
4. **Hardcoded overrides in formula rows (Warning):** Flags rows that mix live formulas with hardcoded numbers across time columns.
5. **Units & currency headers (Warning):** Verifies that rows 1–4 of every sheet state explicit units and currency.

## Output Format

1. **Verdict (PASS / FAIL):** Total sheets, formula cells, input cells, critical errors, and warnings.
2. **Critical Errors (Fix Before Delivery):** Exact sheet, cell coordinate, and formula.
3. **Warnings & Hygiene Notes:** Mixed hardcodes or missing unit headers.
4. **What We Could Not Verify:** Economic realism of forecast assumptions (use `reverse-dcf` or `review-investment-draft` for assumption quality).

## Shared Rules

<!-- partial:claim-labels -->
**Claim labels.** Separate and label material claims as `[reported]`, `[calculated]`, `[inferred]`, `[forecast]`, or `[opinion]`. Show formulas and inputs for calculated figures. Never turn correlation or sequence into causation without a source or an explicit `[inferred]` label.
<!-- /partial -->

<!-- partial:citations-and-unverified-box -->
**Citations and gaps.** Give every material number its fiscal period, filing or source, and as-of date. Report missing values as `n/a` with a reason; never coerce missing data to zero. For third-party figures checked against primary filings: within 1% agrees, 1% to 5% disagrees (show both), and above 5% is flagged at the top. End every research output with a visible **What we could not verify** box listing unread sources, unchecked figures, stale data, and open questions.
<!-- /partial -->

<!-- partial:no-investment-advice -->
**Not investment advice.** This skill is a research tool, not investment advice. It does not recommend buying, selling, or holding any security, set price targets, or give personalized allocation advice. A human must review primary filings and sign off before relying on any output.
<!-- /partial -->


## Automated Audit Scope & Manual Pre-Delivery Checks
`audit_model.py` verifies formula errors, `TABLE()` formula strings, `Checks!C4`, and sheet headers. Before final delivery, also verify manually or via LibreOffice recalculation that: (1) `ALL_CHECKS_PASS` evaluates explicitly to `TRUE`, (2) balance-sheet tolerance meets `0.01` where applicable, (3) no formulas mix hardcoded constants with cell references, and (4) no native Excel Data Tables exist.
