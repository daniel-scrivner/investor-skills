---
name: check-data-sources
description: Use when choosing or auditing data sources for equity research — ranking primary filings vs. secondary feeds, checking free-data limits, survivorship bias, split adjustments, fiscal-year alignment, currency consistency, and data freshness. Not for running SEC pulls directly.
license: MIT
compatibility: Portable Markdown. No runtime dependencies.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "1.0.0"
  date: "2026-12-31"
---

# Check Data Sources

Audit data provenance and free-data limits before relying on any financial dataset, screen, or third-party table.

## Source Hierarchy (Strict Order)

1. **Primary regulatory filings:** SEC EDGAR (`10-K`, `10-Q`, `20-F`, `8-K`, `DEF 14A`, `Form 4`, `13F`, `13D/13G`), home-market regulators (UK FCA/RNS, EU transparency registers, Swedish Finansinspektionen, SEDAR+, HKEX), and official statistical agencies (FRED, BLS, BEA, Federal Reserve).
2. **Company Investor Relations:** Audited statutory annual reports, earnings releases, and investor-day decks (always cross-check non-GAAP tables against GAAP filings).
3. **Labeled third-party aggregators:** Market-data feeds, consensus estimates, or financial websites — always name the vendor, as-of date, and potential discrepancies.

## Data-Hygiene Audit Checklist

| Dimension | Failure mode to catch | Required fix |
|---|---|---|
| **Splits & corporate actions** | Unadjusted historical share counts or prices | Verify split ratio and ex-date against primary filings |
| **Fiscal vs. calendar** | Comparing a June-FYE company directly to a December-FYE peer | Calendarize to LTM or note fiscal period end dates explicitly |
| **Restatements & discontinued ops** | Mixing pre-restatement and post-restatement rows | Pull from the latest comparative filing first |
| **Currency** | Mixing EUR/GBP/JPY 20-F figures with USD market cap | Keep statements in reporting currency; state FX rate and date |
| **Survivorship & look-ahead bias** | Screens or backtests excluding delisted firms or using filing-date-ignored data | Flag survivorship limits explicitly in "What we could not verify" |
| **Free-data limits** | Expecting intraday prices, full analyst estimates, or foreign home-market XBRL from SEC EDGAR alone | State what free primary sources cover and what requires paid/manual data |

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
