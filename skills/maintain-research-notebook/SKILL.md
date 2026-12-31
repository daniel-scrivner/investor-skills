---
name: maintain-research-notebook
description: Use when creating or updating a plain-Markdown, Git-diffable research notebook under ./research/<TICKER>/ — thesis log, invalidation triggers, management promise tracker, blind drift checks, and decision journal. Not for SEC pulls.
license: MIT
compatibility: Python 3.8+ (standard library only, offline). Zero database required.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "1.0.0"
  date: "2026-12-31"
---

# Maintain Research Notebook

Keep durable, Git-diffable plain-Markdown research records per company under `./research/<TICKER>/` with SHA-256 input hashes, observable thesis-invalidation triggers, a five-year management-promise tracker, and a calibrated decision journal.

## Step 1: Initialize or Refresh a Ticker Folder

```bash
python3 scripts/notebook.py COST --thesis "Membership scale moat compounds warehouse FCF."
```

Creates or updates `./research/<TICKER>/`:
- `thesis.md` — dated thesis log and "what changed since last period" summary.
- `invalidation.md` — observable conditions linked to specific filing metrics that would break the thesis.
- `promises.md` — five-year record of management targets, including dropped or redefined targets.
- `decisions.md` — decision journal recording action/pass, confidence %, review date, and separate process vs. outcome grades.
- `manifest.json` — SHA-256 hashes of saved inputs and notebook files.

## Core Discipline

- **Blind thesis comparison (drift check):** Before showing the original thesis, ask the investor to restate today's reasons for owning or watching the stock, then diff the two to surface thesis drift.
- **Annual re-underwriting:** Re-underwrite every active position once a year as if starting from cash.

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
