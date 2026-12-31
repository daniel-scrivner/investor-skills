---
name: audit-filing-footnotes
description: Investigate Notes to Consolidated Financial Statements in a company's Form 10-K and 10-Q to surface accounting policy shifts, off-balance-sheet obligations, debt covenant risks, revenue-recognition nuances, tax anomalies, and period-over-period wording changes.
version: 1.0.0
license: MIT
---

# Audit Filing Footnotes

Use this skill when an investor wants a targeted, note-level accounting investigation rather than a broad company overview (e.g., "audit the revenue-recognition footnote", "check debt covenants and maturities", "compare lease and tax footnotes vs. last year's 10-K", "look for accounting red flags in the latest 10-Q").

---

## Non-Negotiables

1. **Read the actual Note text.** Never summarize a footnote from memory or an earnings press release; work directly from Item 8 (Form 10-K) or Part I, Item 1 (Form 10-Q) Notes to Consolidated Financial Statements.
2. **Always compare two periods.** A footnote's highest-signal insight is usually what **changed** between the prior 10-K/10-Q and the current filing (added language, removed disclosures, shifted useful lives, widened assumptions, or reclassified line items).
3. **Quote exact covenant/policy wording only where precision matters**, citing the exact Note number, filing form, period ended, and filing date.
4. **Keep accounting expense separate from cash flow.** Never call an accrual, reserve, or non-cash expense "cash paid" unless the Cash Flow Statement confirms it.
5. **Label inferences.** Distinguish what the Note explicitly states (**Reported**) from your assessment of its economic risk (**Inferred**).

---

## High-Signal Footnotes to Target

| Footnote Area | What to Extract & Redline | Common Red Flags |
| --- | --- | --- |
| **Revenue Recognition (ASC 606)** | Performance obligations, timing (point-in-time vs. over-time), remaining performance obligations (RPO), contract assets/unbilled receivables, deferred revenue, channel-stuffing or return-reserve policy. | Unbilled receivables growing faster than revenue; lengthening payment terms; changes in principal vs. agent (gross vs. net) recognition. |
| **Debt, Credit Facilities & Covenants** | Principal by tranche, interest rate (fixed vs. floating + swaps), maturity schedule by year, financial covenants (max leverage, min interest coverage), undrawn revolver availability, restricted cash. | Near-term maturity wall (next 24 months); covenant waivers or amendments; rising PIK or convertible dilution overhang; off-balance-sheet factoring/supply-chain finance. |
| **Leases (ASC 842)** | Operating vs. finance lease liabilities, weighted-average remaining lease term, discount rate, undiscounted future cash lease payments by year, sale-leaseback gains. | Large undiscounted lease commitments omitted from headline debt; rising discount rates shrinking present-value liability. |
| **Income Taxes (ASC 740)** | Effective tax rate reconciliation (statutory vs. effective), valuation allowances on DTAs, unrecognized tax benefits (uncertain tax positions), cash taxes paid vs. book tax provision, Pillar Two / jurisdictional shifts. | One-time valuation-allowance releases inflating GAAP net income; large gap between book tax and cash tax paid without clear explanation. |
| **Stock-Based Compensation & Dilution** | Total SBC expense by line item, unrecognized compensation cost + weighted-average recognition period, anti-dilutive shares excluded from diluted EPS, net share settlement cash outflows. | Rising share-count creep despite buybacks; large anti-dilutive overhang that flips dilutive when profitable. |
| **Contingencies, Commitments & Legal (ASC 450)** | Accrued loss reserves, "reasonably possible" loss range in excess of accruals, purchase commitments, guarantees, related-party transactions. | New or expanded "unable to estimate" litigation disclosures; material related-party leases, loans, or revenue. |
| **Goodwill, Intangibles & Useful Lives** | Impairment test headroom, reporting-unit reassignments, changes in estimated useful lives of PP&E or capitalized software. | Extending useful lives (instant margin boost without cash flow); shrinking headroom in a reporting unit. |

---

## Workflow

1. **Scope the question:** Identify the issuer, CIK/ticker, target footnote(s), and the two filings to compare (e.g., FY2025 10-K vs. FY2024 10-K, or Q3 2026 10-Q vs. Q3 2025 10-Q).
2. **Extract reported mechanics:** Capture the exact accounting policy, quantitative tables (with units/currency/dates), and key assumptions.
3. **Run the period-over-period redline:** List every material change in numbers, assumptions, classifications, or wording vs. the prior filing.
4. **Tie to the primary statements:** Reconcile the footnote table back to the Income Statement, Balance Sheet, and Cash Flow Statement (flag any mismatch immediately).
5. **Assess economic significance:** Explain how the footnote changes quality of earnings, true leverage, cash conversion, or downside risk.

---

## Output Format

1. **Bottom Line (Answer First):** One to two sentences stating whether the footnote is clean, nuanced, or flags a material risk/change.
2. **What the Note Covers & Exact Citation** (Form, Note #, Period, Filing Date).
3. **Key Reported Numbers & Mechanics** (compact table with units, currency, and periods).
4. **Changes vs. Prior Filing (Redline)** (specific additions, removals, or assumption shifts).
5. **Why It Matters (Inferred Economic Impact)** (tie directly to earnings quality, cash flow, or solvency).
6. **Open Questions / What We Could Not Verify** (items to ask management or monitor in the next 10-Q/10-K).
