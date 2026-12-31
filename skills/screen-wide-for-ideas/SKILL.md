---
name: screen-wide-for-ideas
description: Use when running a systematic equity screen from a markdown spec — pinning raw-filing ROIC and FCF yield, currency normalization, weight-sensitivity checks, and qualitative triage. Not for single-stock deep dives.
license: MIT
compatibility: Portable Markdown. Pairs with company-first-look and check-data-sources.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "1.0.0"
  date: "2026-12-31"
---

# Screen Wide for Ideas

Run a disciplined, reproducible public-equity screen from a user-supplied Markdown spec to prioritize research time. **Scores prioritize research time; they are never buy signals.**

## Screening Protocol

1. **Pilot first:** Run the spec on one familiar company and confirm the universe and hard exclusions (e.g., SPACs, stale EDGAR filers, financial companies excluded or scored separately from EV metrics) before scaling.
2. **Pin raw-filing formulas:** Compute enterprise-level FCF yield and ROIC (effective tax rate capped at 0%–40%, goodwill included in invested capital) from raw statement lines, never opaque vendor ratios.
3. **Single currency & listing hygiene:** Convert all comparables to one currency (test GBp pence vs. GBP and missing FX rates) and separate domicile from listing country.
4. **Weight sensitivity & random audits:** Keep scoring weights in a separate config file, test how rankings shift under alternative weights/missing-data rules, and audit random and excluded rows as well as top rows.
5. **No-repeat & thin-run honesty:** Do not resurface a recently reviewed ticker unless it filed a new period; if nothing clears the bar, report an empty run instead of lowering standards.
6. **Run versioning:** Stamp every run with spec version, config version, data dates, and confidence tags (`high-confidence`, `needs scrutiny`, `insufficient`).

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
