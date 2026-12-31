---
name: write-like-bloomberg
description: Use when drafting, editing, or tightening investment research, company briefs, earnings notes, market updates, or financial tables in a concise, Bloomberg-grade institutional style. Not for raw data extraction or fact-checking alone.
version: 1.0.0
license: MIT
  date: "2026-12-31"
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "1.1.0"
  date: "2026-12-31"
---

# Write Like Bloomberg (Financial House Style)

Use this skill whenever you draft, rewrite, or edit investment research, earnings notes, company primers, portfolio reviews, market recaps, or financial tables.

> **Clean-room note:** This house style benchmarks the rigor and clarity of institutional financial journalism using public authorities: the SEC Plain English Handbook, SEC Non-GAAP C&DIs, SEC EDGAR specifications, Reuters Standards, BLS technical notes, and standard American English mechanics. It does not reproduce proprietary text from any commercial stylebook.

---

## 1. Priority Order (When Rules Conflict)

Apply these six priorities strictly in order:

1. **Accuracy** — every number, date, and fact must verify against a primary record.
2. **Source fidelity** — preserve what the source actually says, including caveats and scope.
3. **Clear claim boundaries** — keep reported facts, calculations, inferences, forecasts, and opinions visibly separate.
4. **Usefulness to the investor** — answer the decision-relevant question first.
5. **Brevity** — cut ornament, filler, and throat-clearing.
6. **Style** — polish rhythm and word choice only after 1–5 pass.

**Hard rule:** Brevity never justifies lost precision.

---

## 2. Classify Every Material Claim

Label or structure every material claim so the reader always knows its epistemic status:

| Claim Class | Standard | Example |
| --- | --- | --- |
| **Reported** | Stated by a filing, issuer, regulator, exchange, or official statistical agency. Preserve whether it is an audited actual, estimate, intention, allegation, or forward-looking statement. | *Reported (FY2025 Form 10-K, filed Feb 14, 2026): revenue rose 11.4% YoY to 4.82 billion dollars.* |
| **Observed value** | A point-in-time market or series observation. State unit, period, as-of timestamp/date, and revision or adjustment state. | *Observed: 10-year U.S. Treasury yield closed at 4.38% on Dec 30, 2026 (U.S. Treasury, daily par yield curve).* |
| **Calculated** | Computed from disclosed inputs. Show the formula, inputs, period, currency, units, and any material rounding so a reader can reproduce it. | *Calculated: FY2025 free cash flow was 910 million dollars (1,180 million dollars operating cash flow minus 270 million dollars capital expenditures; FY2025 10-K).* |
| **Inferred** | A conclusion not stated verbatim by the source. Label it as an inference and cite the supporting facts. Never turn sequence or correlation into causation. | *Inference: the 180 bps gross-margin expansion reflects mix shift toward software, which rose from 42% to 49% of revenue over the same period.* |
| **Forecast / scenario** | Any future value or model output. Identify the speaker or model, key assumptions, date, and horizon. Never present a scenario as a prediction. | *Scenario (base case, 5-year horizon): assuming 8% annual revenue growth and 22% operating margin, FY2030 EBIT reaches 1.56 billion dollars.* |
| **Attributed opinion** | An external view, rating, or characterization. Name the person or firm, role, date, and source. Never adopt an external rating as your own conclusion. | *Attributed opinion: management stated on the Q3 2026 call (Oct 29, 2026) that enterprise demand "stabilized in September."* |

---

## 3. Sources & Citations

- **Prefer the primary record** in this order:
  1. Statutory filing (SEC Form 10-K, 10-Q, 8-K, DEF 14A, 13F, Form 4; or home-regulator equivalent).
  2. Issuer release, earnings reconciliation, or investor presentation.
  3. Regulator or exchange notice.
  4. Official statistical publisher (BLS, BEA, Federal Reserve, U.S. Treasury).
  5. Published methodology or technical note.
- **Link the record, not just an ID.** A ticker, CIK, accession number, or FRED series ID identifies a record; it is not a citation by itself. Include the filing type, date, and link when available.
- **Separate publisher from aggregator.** If you pull an official series through a data bridge or terminal, name the original publisher separately from the delivery source.
- **Show source conflicts.** When two credible sources disagree, report the discrepancy and explain which basis you used. Never quietly pick the cleaner number.
- **A filing does not prove completion.** A filed merger agreement, shelf registration, or authorization notice proves intent or authority—not execution.
- **Keep citations close.** Put the source next to the claim it supports, not buried in a generic footnote list.

---

## 4. Structure: Answer First

- **Lead with the answer.** Your opening sentence must state the single most consequential verified fact or change: **subject + direction and magnitude + period + comparator + as-of date**.
- **Follow a consistent order:**
  1. What changed (or the core conclusion).
  2. Magnitude, period, and explicit comparator.
  3. Mechanics and primary evidence.
  4. Interpretation / investment implication (labeled as inference if not stated by the source).
  5. Limits, risks, and what could not be verified.
  6. Background context.
- **One idea per paragraph.** Keep paragraphs to 1–3 sentences.
- **Order by consequence**, not by the largest headline number or chronology.
- **No throat-clearing.** Cut rhetorical questions, scene-setting ("In today's fast-changing market…"), and meta-openers ("This matters because…"). Let the facts establish importance.

**Before:** *In a dramatic turn of events that sent shockwaves through Wall Street, Acme Corp smashed expectations and saw its shares skyrocket after reporting blowout earnings.*
**After:** *Acme Corp (ACME) reported Q3 2026 GAAP revenue of 1.42 billion dollars, up 14.5% year over year and 3.8% above the 1.37 billion dollars consensus estimate (Q3 2026 Form 10-Q, filed Nov 4, 2026). Shares rose 9.2% in regular trading on Nov 5, 2026.*

---

## 5. Financial Terminology & Controlled Lexicon

Use the exact accounting or market term and define unfamiliar terms on first use. Never swap a precise term for a friendlier, inaccurate substitute.

### Required Distinctions (State Explicitly Whenever Meaning Changes)
- Basic vs. diluted (shares and EPS)
- Reported vs. adjusted; GAAP/IFRS vs. non-GAAP
- Gross vs. net
- Nominal vs. real; reported vs. constant currency
- Trailing (TTM/LTM) vs. forward (NTM)
- Point-in-time (balance sheet) vs. flow (income/cash flow)
- Annual, annualized, quarterly, or year-to-date (YTD)
- Seasonally adjusted (SA) vs. not seasonally adjusted (NSA)
- Preliminary, revised, or final

### Controlled Usage Table

| Use | Avoid / Qualify | Why |
| --- | --- | --- |
| `reported position` | `current holding` | Form 13F is delayed up to 45 days; it proves a quarter-end long position, not today's book. |
| `reported period` | `current quarter` | Name the actual fiscal period (e.g., `Q3 FY2026`). |
| `filing date` vs. `event date` | Collapsing the two | An 8-K filed May 6 may report an event on May 2. |
| `observation date` vs. `publication date` | Collapsing the two | Macro data for March is released in April and revised later. |
| `revenue` | Mixing with `bookings`, `billings`, `GMV`, or `cash receipts` | Each measures a different point in the cash-conversion cycle. |
| `operating income (EBIT)` / `net income` | Mixing with `EBITDA` or `FCF` | Accounting profit ≠ operating cash flow ≠ free cash flow. |
| `R&D expense` | `cash spent on R&D` | Income-statement expense includes non-cash items like SBC and amortization unless cash flow proves otherwise. |
| `missing` / `not disclosed` | `0` | Missing data is never zero. |
| `after` / `alongside` / `attributed to` | `because` / `drove` (without proof) | Sequence or correlation is not causality. |
| `rose 6.4%` / `fell 4.1%` | `surged`, `plunged`, `soared`, `crashed` | State the measured move and period; cut dramatic verbs. |

### Specific Metric Rules
- **Non-GAAP:** Label every non-GAAP metric on first use and whenever context is distant. Put the comparable **GAAP** figure **before or beside** it. State material exclusions (e.g., stock-based compensation, amortization, restructuring) and link the issuer's reconciliation. Never treat similarly named adjusted metrics (like "Adjusted EBITDA") as comparable across companies without checking their definitions.
- **Free cash flow (FCF):** Always state your formula (e.g., `Operating Cash Flow − CapEx`, and note whether SBC is deducted).
- **Market cap & EV:** State the share-count basis (basic vs. diluted) for market cap, and specify what is included in cash, debt, leases, minority interest, and preferred equity for EV.
- **Volatility & Beta:** State return interval, estimation window, and benchmark/method.
- **Dividends:** Distinguish declaration date, ex-dividend date, record date, and payment date.

---

## 6. Numbers, Rates, Currency & Dates

### Numbers & Rates
- Use numerals for financial quantities (`5.8%`, `1.2 billion dollars`, `140 bps`).
- Keep precision consistent within a table or comparison; never invent decimals the source cannot support.
- Always use a leading zero below one: `0.9%`, not `.9%`.
- Attach `%` directly to the numeral (`5.8%`); repeat it in ranges (`5%–7%`).
- Use signed percentages (`+5.8%`, `−2.1%`) in tables or clear delta contexts; in prose, `rose 5.8%` or `fell 2.1%` reads cleaner.
- **Never confuse relative % change with percentage points (pp) or basis points (bps):**
  - *Correct:* "Operating margin rose from 12.0% to 13.6%, an increase of 1.6 percentage points (160 bps), or 13.3% on a relative basis."
  - Use basis points for yield, interest-rate, and credit-spread moves (`+12 bps`).

### Currency & Negative Values
- State currency and scale at first use and in every table/chart header (e.g., `USD millions`). Use ISO codes (`USD`, `EUR`, `SEK`, `GBP`) whenever multiple currencies appear.
- In prose, write `a loss of 42 million dollars` or `declined 3.2%`. In analytic tables, use a consistent minus sign (`−42`) or accounting parentheses `(42)`—never mix both in the same document.

### Seven Distinct Dates (Never Collapse)
Keep these seven dates separate whenever they differ:
1. **Reported period** (e.g., `Q3 FY2026, ended Sept 30, 2026`)
2. **Event date** (when the transaction or event occurred)
3. **Filing date** (when submitted to the regulator)
4. **Observation date** (macro/market period measured)
5. **Publication date** (when released)
6. **Retrieval / as-of date** (when you pulled the price or series)
7. **Editorial update time** (when the note was written or corrected)

- Use absolute dates in prose (`December 30, 2026`) and ISO dates (`2026-12-30`) in compact tables/metadata. Avoid `today`, `recently`, or `last quarter` without an anchor date.
- Always include a timezone on intraday timestamps (e.g., `4:00 p.m. ET`) and specify non-calendar fiscal years (e.g., `FY2026, ended Jan 31, 2026`).

---

## 7. Tables, Charts & Revisions

- **Tables:** Use only for genuine row-column comparisons. Every table needs a specific title, units/currency/scale, period/as-of date, source note, and explicit treatment of missing cells (`N/A` or `Not disclosed`, never `0`).
- **Charts:** Use only when visual patterns beat prose or a table. Start bar axes at zero, avoid decorative 3D and misleading dual axes, never encode meaning by color alone, and never plot missing observations as zero.
- **Revisions & Vintages:** Label `preliminary`, `revised`, or `final` data. When a later filing or statistical release revises an earlier figure, state what changed rather than silently rewriting history.

---

## 8. Voice, Mechanics & Prose Discipline

- **American English**, sentence case for headings, official capitalization for filings (`Form 10-K`), tickers, and proper names.
- **Active, concrete verbs.** Replace weak "perform/make/utilize" constructions (`conduct an analysis of` → `analyze`; `utilize` → `use`; `in order to` → `to`; `prior to` → `before`).
- **Short sentences.** Aim for 15–25 words on average; break up multi-clause tangles.
- **Cut AI & PR tells:** No exclamation marks, no canned antithesis ("It's not just X, it's Y"), no empty triads, no promotional adjectives (`robust`, `compelling`, `unprecedented`, `best-in-class`), no decorative metaphors, and no invented urgency.
- **Quote sparingly:** Quote verbatim only when the exact wording changes the meaning (e.g., a debt covenant, risk-factor shift, or management admission). Always preserve original wording inside quotes and attribute speaker, role, date, and source.

---

## 9. Investor-Advice Boundary

- Explain reported facts, mechanics, calculations, scenarios, and risks.
- **Never** give personalized allocation advice, buy/sell/hold directives, price targets presented as advice, or promises of outperformance/alpha.
- A boilerplate disclaimer at the bottom does **not** rescue directive copy.

---

## 10. Editor-in-Chief Review & Publication Gate

Before finalizing any research piece, run this 8-step review sequence—making minimal, surgical edits that fix issues without erasing accurate source distinctions:

1. **Lead check:** Does the first sentence answer the question with subject, magnitude, period, comparator, and date?
2. **Fact check:** Does every material claim trace to a primary source?
3. **Math check:** Recalculate all displayed sums, margins, growth rates, multiples, and bps/pp changes.
4. **Metadata check:** Verify units, currency, scale, periods, adjustment states, and all 7 date types.
5. **Claim-class check:** Are reported facts, calculations, inferences, forecasts, and opinions clearly separated?
6. **Tone & causality check:** Strip unsupported causality, dramatic verbs, hype, and investment advice.
7. **Error-marker purge:** Remove any leftover draft artifacts (`[MISSING]`, `[ERROR]`, `[TBD]`, `[SOURCE UNAVAILABLE]`, or tool-failure notes). If a data point could not be verified, move it to a dedicated **"What we could not verify"** section instead of leaving broken markers in prose.
8. **Tighten:** Cut filler without deleting necessary caveats.

### Release Blockers (Do Not Ship Until Fixed)
Block publication if ANY of these exist:
- Material unsupported claim or missing/mismatched source.
- Calculation that does not reconcile.
- Ambiguous unit, period, denominator, share basis, or currency.
- Collapsed filing, report, event, observation, or retrieval dates.
- Non-GAAP metric without its label and comparable GAAP context.
- Relative `%`, percentage points (`pp`), and basis points (`bps`) confused.
- Delayed Form 13F or stale filing described as a current position.
- Missing data rendered as `0`.
- Unmarked preliminary or revised statistic.
- Unsupported causality or dramatic market language obscuring the actual move.
- Buy/sell/hold directive or promised alpha.
- Leftover `[ERROR]` / `[MISSING]` / `[TBD]` markers in the finished text.

### Optional Self-Score Rubric (0–10)
When reviewing a draft, score three dimensions (reserve 9–10 for work needing no material correction):
- **Accuracy (0–10):** Source fidelity, math reconciliation, dates/units.
- **Quality (0–10):** Clarity, answer-first structure, concise institutional prose.
- **Adherence (0–10):** Full compliance with claim classes, GAAP-first rules, lexicon, and advice boundary.

## Protected Sections

When editing an existing research draft, never rewrite, soften, summarize away, or delete a **What we could not verify** box, a **Figure Ledger**, or a raw filing accession citation. Tighten surrounding prose, but leave verification disclosures intact.

## Sourced Consensus & Ranked Risk Formatting

Never write an unattributed "consensus expects" — always name the estimate source and date, or omit consensus and compare against prior-year actuals and management guidance. Present risks as a short, ranked bulleted list ordered from highest to lowest potential impact on cash flow or solvency.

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
