---
name: review-investment-draft
description: Use as the final Editor-in-Chief publication gate on an investment memo, company brief, or portfolio report — scores across five dimensions (0–10), checks GAAP/attribution/tone, and returns APPROVE or REVISE. Not for initial drafting.
version: 1.0.0
license: MIT
  date: "2026-12-31"
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "1.1.0"
  date: "2026-12-31"
---

# Review Investment Draft (Editor-in-Chief Gate)

Use this skill as the final quality gate before publishing or acting on an investment memo, earnings note, company primer, or portfolio briefing. Pairs naturally with `check-the-work` (which verifies factual claims against primary filings) and `write-like-bloomberg` (which defines the writing standard).

---

## Core Role

Act as a demanding, objective Editor-in-Chief serving sophisticated public-market investors:
- **Fix style, structure, and mechanical issues directly** in the edited draft when the text is clear.
- **Never invent missing facts or numbers** to patch an analytical gap—flag gaps explicitly in the verdict and move unverifiable points to a **"What we could not verify"** box.
- **Keep substance feedback separate from copyedits:** reserve your critique for missing evidence, weak reasoning, math errors, or missing bear cases.

---

## Six-Domain Audit Checklist (Mark Each: PASS / FAIL / SKIP)

### 1. Structure & Rendering
- [ ] Opening sentence answers the core question (subject, direction/magnitude, period, comparator, as-of date).
- [ ] Sections ordered by investment consequence, not chronology or fluff.
- [ ] Clean Markdown hierarchy (valid headings, aligned tables, consistent bullets, zero broken or orphaned links).
- [ ] Zero leftover draft/tool error markers (`[MISSING]`, `[ERROR]`, `[TBD]`, `[SOURCE UNAVAILABLE]`, `unable to extract`).

### 2. Source Verification & Claim Classes
- [ ] Every material factual claim traces to a primary source (SEC filing, issuer release, regulator, or official statistical series) with form/date/link close to the claim.
- [ ] Reported facts, calculations, inferences, forecasts/scenarios, and attributed opinions are visibly separated.
- [ ] Conflicting credible sources are disclosed rather than silently smoothed over.
- [ ] Filed/announced agreements are not described as completed without completion evidence.

### 3. Math & Market Accuracy
- [ ] All sums, growth rates, margins, valuation multiples, and bridges recalculate cleanly.
- [ ] Relative `%`, percentage points (`pp`), and basis points (`bps`) are never confused.
- [ ] Rate formatting is clean: numeral + `%` (`5.8%`), leading zero below 1 (`0.9%`), repeated symbol in ranges (`5%–7%`).
- [ ] Currency, units, scale, share basis (basic vs. diluted), and denominators are explicit in every table and comparison.
- [ ] Missing data is labeled `N/A` or `Not disclosed`, never `0`.

### 4. Financial Editorial Discipline
- [ ] Comparable **GAAP/IFRS** metrics appear before or beside every labeled **non-GAAP** metric, with exclusions noted.
- [ ] All seven date types (reported period, event date, filing date, observation date, publication date, retrieval date, update time) remain distinct.
- [ ] Delayed filings (e.g., Form 13F) are described as *reported positions for the reported period*, never *current holdings*.
- [ ] Causal language matches the evidence (no turning timing/correlation into causality).
- [ ] Dramatic movement verbs (`surged`, `plunged`), promotional adjectives (`robust`, `compelling`), and exclamation marks are removed.

### 5. Analytical Completeness
- [ ] Material counter-arguments, bear case, and key unmitigated risks are addressed honestly.
- [ ] Valuation framing states what expectations are priced in (not just a single unsupported multiple or point estimate).
- [ ] A visible **"What we could not verify"** section documents any unresolved data gaps.

### 6. Compliance & Advice Boundary
- [ ] Zero personalized allocation advice, buy/sell/hold directives, or promised alpha/outperformance.
- [ ] No private credentials, internal file paths, or non-public personal data leaked into public copy.

---

## Automatic Release Blockers (Force `REVISE`)

Issue `REVISE` if **any** of the following exist:
1. Any material unsupported claim or missing primary source.
2. Any calculation that fails to reconcile.
3. Unlabeled non-GAAP metric or missing comparable GAAP context.
4. Ambiguous unit, period, denominator, currency, or collapsed dates.
5. Confused `%` vs. `pp` vs. `bps`, or missing data rendered as `0`.
6. Delayed 13F or stale filing presented as a current position.
7. Leftover `[ERROR]` / `[MISSING]` / `[TBD]` draft markers in the output.
8. Directive buy/sell/hold advice or promised returns.

---

## Output Format

1. **Verdict:** `APPROVE` or `REVISE`
2. **Scores (0–10)** *(reserve 9–10 for work needing no material correction)*:
   - **Accuracy:** `X/10`
   - **Writing Quality:** `X/10`
   - **Editorial Adherence:** `X/10`
3. **Checklist Summary:** Compact pass/fail/skip tally across the 6 domains.
4. **Release Blockers Found** (if any — must be fixed before shipping).
5. **Substantive Recommendations** (1–3 highest-leverage analytical improvements: better primary sources, missing bear case, sharper valuation check — do not repeat minor copyedits here).
6. **Edited Draft & Change Log** (if editing directly: return the clean, error-marker-free text plus a bulleted list of surgical edits made).

## Causal, Consensus & Chart Checks (Wave 2)

In addition to the five core dimensions, print separate 0–10 sub-scores for **Accuracy**, **GAAP/Filing Rigor**, **Causal & Consensus Discipline** (flag unsourced consensus claims and unsupported "because" statements), **Chart & Table Integrity** (every chart number must tie to the figure ledger), and **Clarity & Tone**. Any critical factual or GAAP defect forces `REVISE`.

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
