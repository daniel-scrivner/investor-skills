# SEC Filings, Identifiers & Data Hygiene

## Core SEC Filings
- **Form 10-K:** Audited annual report (Business, Risk Factors, MD&A, 3 statements, Footnotes, ICFR). Due 60/75/90 days after fiscal year-end (large accelerated / accelerated / non-accelerated). Foreign private issuers file **Form 20-F** (or **40-F** for Canadian MJDS issuers).
- **Form 10-Q:** Unaudited quarterly report (Q1, Q2, Q3; no separate Q4 10-Q—compute Q4 as `FY 10-K − 9M Q3 10-Q`). Watch for YTD vs. standalone 3-month columns!
- **Form 8-K:** Current report for material events (due within 4 business days): earnings releases (Item 2.02), M&A/material agreements (Item 1.01), auditor changes (Item 4.01), non-reliance/restatements (Item 4.02), leadership changes (Item 5.02).
- **DEF 14A (Proxy Statement):** Annual shareholder meeting proxy—goldmine for executive compensation metrics, CEO pay vs. performance, insider beneficial ownership, related-party transactions, board independence, and share pledging.
- **Form 13F (13F-HR):** Quarterly long-only U.S. Section 13(f) equity/option holdings of institutional managers with ≥$100M AUM. **Excludes** short positions, cash, bonds, and most non-U.S. shares.
- **Form 4:** Insider (officer, director, >10% holder) transaction report, due within **2 business days**. Distinguish open-market buys/sells (codes `P` / `S`) from pre-scheduled 10b5-1 plans, option exercises, and tax-withholding dispositions.
- **Schedule 13D / 13G:** Beneficial ownership ≥5% of a voting equity class. **13D** = active/activist intent (due within 5 business days; Item 4 states purpose); **13G** = passive institutional/qualified investor.

## Identifiers & Machine-Readable Data
- **CIK (Central Index Key):** Permanent 10-digit SEC EDGAR entity identifier (more durable than tickers, which change or get recycled).
- **Accession Number:** Unique 18-digit SEC filing ID (`0000320193-25-000106`) pinning a claim to an exact document version.
- **CUSIP / ISIN / FIGI:** Security-level identifiers—CUSIP (9-char North America), ISIN (12-char global, country prefix + CUSIP/SEDOL), OpenFIGI (open global standard distinguishing share classes and venues).
- **XBRL Facts:** Machine-readable tagged financial numbers (`us-gaap:`, `ifrs-full:`, `dei:`) filed with 10-K/10-Q/20-F and served via SEC EDGAR CompanyFacts JSON. Always cross-check custom extension tags and period contexts against the HTML filing.

## Critical Data-Hygiene Concepts
- **13F Lag:** Structural reporting delay of up to **45 calendar days** after quarter-end (plus amendments). A 13F table is always a historical snapshot, never a live portfolio.
- **As-Of Date vs. Filing Date vs. Freshness:** Always separate the *economic measurement date* (as-of date, e.g., Sep 30) from the *publication date* (filing date, e.g., Nov 14) and elapsed age (freshness).
- **Fiscal vs. Calendar Year:** Many retailers end fiscal years on Jan 31 (so "FY2026" is mostly calendar 2025). Calendarize LTM/NTM periods before comparing peers.
- **Restatement vs. Revision vs. Amendment (`/A`):** An amendment (`10-K/A`, `13F-HR/A`) updates a prior filing; a **Big R restatement** (Item 4.02 non-reliance) invalidates prior financials; a **Little r revision** corrects immaterial prior errors prospectively.
- **Primary Source & Provenance:** Always cite the exact filing, exhibit, accession number, and period—not unverified third-party aggregator summaries.
- **Non-GAAP Reconciliation:** Under SEC Reg G / Item 10(e), every non-GAAP metric must reconcile to the most directly comparable GAAP measure. Always inspect the bridge.
- **Entity Resolution & Coverage:** Distinguish parent holding company from operating subsidiaries, ADRs from local ordinaries, and confirm whether a screen/dataset actually covers international or microcap issuers before concluding "none found."
- **Base Rates:** Historical frequency of an outcome in a relevant reference class (e.g., % of $5B+ firms sustaining 20% CAGR for 5 years). Anchors forecasts against optimism bias.
