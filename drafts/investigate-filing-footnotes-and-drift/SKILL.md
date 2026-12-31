---
name: investigate-filing-footnotes-and-drift
description: Downloads a company's latest two 10-K filings directly from SEC EDGAR, extracts targeted footnote excerpts (leases, income taxes, revenue recognition, debt covenants, segments, contingencies), and diffs Item 1A Risk Factors year-over-year to surface newly added or removed risks with accession provenance. Use whenever someone asks to check footnotes, accounting red flags, or what changed in risk factors.
license: MIT
compatibility: Python 3.8+ (standard library only). Requires network access to sec.gov and data.sec.gov. No API keys required.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "0.1.0-draft"
  date: "2026-12-30"
---

# Investigate Filing Footnotes and Risk-Factor Drift

Most accounting surprises and emerging business risks show up in 10-K footnotes and Item 1A wording changes long before they hit headline EPS. This skill fetches the two most recent 10-K HTML documents directly from SEC EDGAR, strips HTML cleanly, extracts focused footnote snippets by topic, and runs a deterministic year-over-year diff on Item 1A Risk Factors.

## Inputs

- **Ticker or CIK** (e.g., `COST`).
- **Contact User-Agent** (`--user-agent "Name you@example.com"` or `SEC_USER_AGENT`).
- **Topic** (optional: `all`, `lease`, `tax`, `revenue`, `debt`, `segment`, `contingency`).

## Step-by-Step Method

1. **Resolve CIK** and fetch `https://data.sec.gov/submissions/CIK{cik}.json`.
2. **Download the two most recent `10-K` HTML filings** from `https://www.sec.gov/Archives/edgar/data/{cik_int}/{acc_nodash}/{doc}`.
3. **Strip HTML deterministically** (removing `<script>`, `<style>`, hidden iXBRL blocks `ix:header` / `ix:hidden`).
4. **Extract Item 1A Risk Factors** from both 10-Ks (skipping the Table of Contents occurrence and capturing the body section).
5. **Diff Item 1A year-over-year:** Report word count change (`[calculated]`), newly added/revised paragraphs, and removed paragraphs (`[reported]`).
6. **Extract Footnote Topic Snippets** from the Notes to Consolidated Financial Statements for `lease`, `tax`, `revenue`, `debt`, `segment`, and `contingency`.

## Run the Script

```bash
python3 scripts/footnotes_drift.py COST --user-agent "Name you@example.com" --topic all
```

## Output Template

1. **Provenance Header:** Latest 10-K & Prior 10-K filing dates, accession numbers, and direct SEC EDGAR URLs.
2. **Item 1A Risk-Factor Drift Summary (`[calculated]`):** Word count delta, added/removed paragraph counts, and verbatim new risk paragraphs (`[reported]`).
3. **Footnote Topic Extracts (`[reported]`):** Verbatim excerpts by topic.
4. **Analyst Red-Flag Synthesis (`[inferred]`):** Clearly separated from verbatim quotes.
5. **What We Could Not Verify:** Full numeric footnote tables (link the 10-K URL and `FilingSummary.xml` for full HTML table inspection).

## Verification Checks

- Confirm the script matched the *body* Item 1A (>1,000 words), not the Table of Contents entry.
- Verify every quoted risk or footnote excerpt appears verbatim in the linked 10-K accession.

## Known Pitfalls

- **iXBRL Hidden Headers:** Always strip `ix:header` and `ix:hidden` before text extraction.
- **Table of Contents False Matches:** Always select the longest body match for `Item 1A. Risk Factors`.
