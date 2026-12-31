---
name: accounting-red-flags
description: Use when screening for earnings manipulation, cash-flow divergence, aggressive revenue recognition, off-balance-sheet liabilities, Beneish M-Score, Piotroski F-Score, or Altman Z-Score. Not for pulling raw SEC filings.
license: MIT
metadata:
  version: "1.0.0"
  category: reference
  date: "2026-12-31"
---

# Accounting Red Flags & Forensic Earnings Quality

Use this skill whenever auditing a company's 10-K, 10-Q, 20-F, 8-K, or earnings release for accounting aggressiveness, deteriorating earnings quality, hidden leverage, or governance risk.

## Forensic Mindset & Core Rules

1. **Cash is harder to fake than earnings.** Accounting profit relies on judgment, estimates, and timing; cash flow leaves a physical trail. Whenever GAAP Net Income grows smoothly while `CFO − CapEx` stagnates or shrinks over 2–3 years, assume something is wrong until proven otherwise.
2. **Read the footnotes and changes in language first.** Red flags rarely sit in headline press releases. Compare the current 10-K against the prior year's 10-K for changes in: Critical Accounting Estimates, Revenue Recognition policies, useful lives, segment definitions, auditor opinion (CAMs), and non-GAAP reconciliations.
3. **Separate benign business shifts from manipulation.** Fast organic growth legitimately absorbs working capital; a single quarter's DSO blip can be seasonal. Flag a red flag as **High Severity** only when corroborated across multiple statements (e.g., DSO surging + gross margin magically expanding + receivables factoring + CFO/NI < 0.7x).
4. **Never fabricate fraud accusations.** Report observable accounting facts, exact filing line items, period-over-period shifts, and specific questions management must answer.

## Reference Map (Load Only What You Need)

- **`references/revenue-and-margin-tricks.md`** — Premature revenue recognition, channel stuffing, bill-and-hold, percentage-of-completion, gross-vs-net GMV inflation, capitalized operating costs (software/commissions/R&D), depreciation-life extensions, and "big bath" restructuring games.
- **`references/cash-flow-and-accrual-divergence.md`** — Operating vs. investing cash flow misclassification, receivables factoring/securitization, supply-chain financing (reverse factoring), working-capital liquidation, SBC cash-flow illusion, and Sloan Accrual diagnostics.
- **`references/balance-sheet-and-off-bs-traps.md`** — Serial-acquirer goodwill/cookie-jar reserve games, stale inventory/obsolescence, operating leases, VIEs/unconsolidated JVs, pension deficits, purchase commitments, and debt-covenant / maturity-wall cliffs.
- **`references/governance-non-gaap-and-forensic-scores.md`** — Beneish M-Score (8-variable formula & thresholds), non-GAAP ("Adjusted EBITDA") abuse patterns, auditor turnover & internal-control material weaknesses (ICFR), related-party transactions, and executive incentive misalignment.

## Quick Triage Checklist (First 5 Minutes on Any 10-K)
1. **Cash-to-Earnings:** Is 3-year cumulative `CFO / Net Income ≥ 1.0x` (and `(CFO − SBC) / Net Income` healthy)?
2. **Working-Capital Divergence:** Are Accounts Receivable or Inventory growing materially faster than Revenue?
3. **Non-GAAP Gap:** Is Adjusted EBITDA or Non-GAAP EPS >20% above GAAP, or widening every year?
4. **Share Count & SBC:** Is diluted share count rising despite "buybacks," or is `SBC > 5% of Revenue`?
5. **Auditor & Controls:** Any material weakness in ICFR (Item 9A), auditor resignation, late filing (NT 10-K/10-Q), or restatement?

## Shared Rules

<!-- partial:gaap-first -->
**GAAP/IFRS first.** Lead with reported GAAP or IFRS figures before any non-GAAP or adjusted metric. Show adjusted figures beside GAAP, never instead of them, and name the adjustments.
<!-- /partial -->

<!-- partial:claim-labels -->
**Claim labels.** Separate and label material claims as `[reported]`, `[calculated]`, `[inferred]`, `[forecast]`, or `[opinion]`. Show formulas and inputs for calculated figures. Never turn correlation or sequence into causation without a source or an explicit `[inferred]` label.
<!-- /partial -->

<!-- partial:no-investment-advice -->
**Not investment advice.** This skill is a research tool, not investment advice. It does not recommend buying, selling, or holding any security, set price targets, or give personalized allocation advice. A human must review primary filings and sign off before relying on any output.
<!-- /partial -->
