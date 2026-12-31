---
name: analyze-portfolio
description: Use when analyzing a local CSV of portfolio holdings for concentration, shared sector/currency/geography/customer overlap, factor exposures, and historical stress-period replays. Local only; never uploads. Not for buy/sell advice.
license: MIT
compatibility: Python 3.8+ (standard library only, 100% offline/local). Pairs with build-portfolio-tracker and factor-exposure-and-return-decomposition.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "1.0.0"
  date: "2026-12-31"
---

# Analyze Portfolio

Run local concentration, overlap, and historical stress-period scenario analysis on a user-supplied holdings CSV. **Holdings stay strictly local and are never uploaded. Scenario analysis only — no buy, sell, hold, or sizing instructions.**

## Step 1: Run the Local Portfolio Analyzer

```bash
python3 scripts/portfolio_check.py holdings.csv
```

Expected CSV columns: `ticker,market_value,sector,currency,geography`.

## Step 2: Deep Risk & Overlap Checks

1. **Hidden concentration:** Look beyond single-position weights for shared end-markets, shared cloud/semiconductor suppliers, shared customers, and correlated FX exposures.
2. **Factor & macro cross-check:** Pair with `factor-exposure-and-return-decomposition` and `us-macro-regime-brief` to test rate, credit, and growth-style crowding.
3. **Portfolio pre-mortem & stress replays:** Replay 2008 GFC, 2020 liquidity shock, 2022 rate/duration shock, and USD +15% FX shock as scenarios; compare any prospective idea against existing holdings after tax and switching-cost friction.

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
