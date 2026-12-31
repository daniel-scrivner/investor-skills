---
name: model-to-memo
description: Use when summarizing any Excel financial model (.xlsx) into a cited research memo — reading Named Ranges, Checks status, and the Sources ledger into a structured write-up with a What We Could Not Verify box. Not for building models.
license: MIT
compatibility: Python 3.8+ with optional openpyxl (pip install openpyxl). Runs 100% offline.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "1.0.0"
  date: "2026-12-31"
---

# Model to Memo

Translate any `BASELINE_STANDARD` v1.0 Excel workbook (`.xlsx` + sidecar `.manifest.json`) into a concise, cited Markdown research memo by reading Named Ranges, `Checks`, and the `Sources` tab directly — eliminating transcription errors.

## Run the Extractor

```bash
python3 scripts/model_to_memo.py path/to/model.xlsx
```

## Synthesis Rules

1. Trace every printed figure to its Named Range, sheet/cell coordinate, and `Sources` row.
2. Label every historical figure `[reported]`, derived ratio `[calculated]`, and projection `[forecast]`.
3. Polish prose with `write-like-bloomberg` and verify with `check-the-work` before delivery.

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


**Verification Gate:** `model_to_memo.py` reports `UNVERIFIED` whenever `Checks!C4` and the sidecar manifest do not both explicitly confirm `TRUE`. Never publish a memo whose Checks status is `FAIL` or `UNVERIFIED`, and verify individual `Sources` rows for every material figure cited.
