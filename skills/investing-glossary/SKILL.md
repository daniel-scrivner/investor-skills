---
name: investing-glossary
description: Use when defining, explaining, or verifying public-equity investing terminology, 3-statement line items, SEC filing types, data hygiene (13F lag, restatements, fiscal vs. calendar), factor models, market microstructure, or corporate actions. Not for pulling live SEC data.
license: MIT
compatibility: Portable Markdown. No runtime dependencies.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "1.0.0"
  date: "2026-12-31"
---

# Investing Glossary & Data-Hygiene Reference

Canonical plain-English reference for public-equity investing terminology, SEC filing types, statement line items, factor math, market structure, and corporate actions.

## Reference Modules

Load only the module needed for the user's question:

- [Financial Statements](references/financial-statements.md): Income statement, balance sheet, cash flow, working capital, and GAAP vs. non-GAAP line items.
- [SEC Filings & Data Hygiene](references/sec-filings-and-data-hygiene.md): 10-K, 10-Q, 8-K, 20-F, DEF 14A, 13F/13D/13G, Form 4, restatements, 53-week years, and survivorship bias.
- [Corporate Actions & Ownership](references/corporate-actions-and-ownership.md): Splits, spin-offs, buybacks, convertibles, dual-class shares, ADRs, and tender offers.
- [Factors & Market Math](references/factors-and-market-math.md): Alpha, beta, Sharpe, Sortino, drawdown, CAGR, factor premia, and return decomposition.
- [Market Structure & Macro](references/market-structure-and-macro.md): Liquidity, bid-ask spreads, short interest, yield curve, credit spreads, and inflation gauges.

## Shared Rules

<!-- partial:gaap-first -->
**GAAP/IFRS first.** Lead with reported GAAP or IFRS figures before any non-GAAP or adjusted metric. Show adjusted figures beside GAAP, never instead of them, and name the adjustments.
<!-- /partial -->

<!-- partial:no-investment-advice -->
**Not investment advice.** This skill is a research tool, not investment advice. It does not recommend buying, selling, or holding any security, set price targets, or give personalized allocation advice. A human must review primary filings and sign off before relying on any output.
<!-- /partial -->
