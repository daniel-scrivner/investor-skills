---
name: track-insiders-and-ownership
description: Parses raw SEC Form 4 XML insider filings and lists Schedule 13D/13G >5% and activist ownership filings directly from SEC EDGAR. Separates open-market buys (P) and sells (S) from grants (A), tax withholdings (F), option exercises (M), and 10b5-1 planned trades, and flags cluster buying or selling. Use whenever someone asks whether insiders are buying or selling, or who the >5% / activist holders are.
license: MIT
compatibility: Python 3.8+ (standard library only). Requires network access to sec.gov and data.sec.gov. No API keys required.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "0.1.0-draft"
  date: "2026-12-30"
---

# Track Insiders and Ownership

Headlines about "insider selling" routinely mix routine stock grants, tax withholdings, option exercises, and pre-scheduled 10b5-1 sales with discretionary open-market conviction trades. This skill parses the raw Form 4 XML directly so every transaction is classified cleanly by SEC transaction code.

## Inputs

- **Ticker or CIK** (e.g., `COST`).
- **Contact User-Agent** (`--user-agent "Name you@example.com"` or `SEC_USER_AGENT`).
- **Max Form 4s to parse** (default `20` most recent Form 4 filings).

## Step-by-Step Method

1. **Resolve CIK** via `https://www.sec.gov/files/company_tickers.json`.
2. **Pull filing index** from `https://data.sec.gov/submissions/CIK{cik}.json`.
3. **Locate raw Form 4 XML files:** For each recent `4` or `4/A` filing, strip any XSLT prefix (e.g., `xslF345X05/`) from `primaryDocument` to fetch the raw XML at `https://www.sec.gov/Archives/edgar/data/{cik_int}/{acc_nodash}/{raw_xml}`.
4. **Parse non-derivative transactions** in XML (`<nonDerivativeTransaction>`): owner name, title, transaction date, transaction code (`P`, `S`, `A`, `F`, `M`, `G`, `J`), shares, price, dollar value (`shares * price`, `[calculated]`), post-trade shares, and Rule 10b5-1 flag (`<aff10b5One>` or footnote match).
5. **Aggregate & detect clusters:** Separate **Open-Market Buys (`P`)** and **Open-Market Sells (`S`)** (discretionary vs. 10b5-1) from non-open-market codes.
6. **List Schedule 13D / 13G filings:** Pull recent `SC 13D`, `SC 13D/A`, `SC 13G`, `SC 13G/A` filings with dates, accession numbers, and EDGAR URLs.

## Run the Script

```bash
python3 scripts/insiders.py COST --user-agent "Name you@example.com" --limit 20
```

## Output Template

1. **Summary KPIs (`[calculated]`):** Lookback window, count & dollar value of Open-Market Buys (`P`), Open-Market Sells (`S`) split by 10b5-1 vs. discretionary, distinct buyers/sellers.
2. **Open-Market Transactions Table (Code P & S Only) (`[reported]`):** Date, Insider, Role, Code, 10b5-1?, Shares, Price, Value ($), Accession.
3. **Non-Open-Market Activity Summary:** Counts of grants (`A`), tax withholdings (`F`), exercises (`M`), gifts (`G`).
4. **Recent Schedule 13D / 13G (>5% & Activist) Filings:** Form, filing date, accession, direct URL.
5. **What We Could Not Verify:** Derivative-only Form 4 tables, Form 144 planned-sale notices, indirect family-trust beneficial ownership footnotes.

## Verification Checks

- Verify the raw XML (not XSLT-rendered HTML) was parsed.
- Confirm `P` and `S` totals exclude code `F` (tax withholding) and code `A` (RSU grants).
- Check every transaction value equals `shares * price` and carries its Form 4 accession number.

## Known Pitfalls

- **XSLT Prefix in `primaryDocument`:** Strip `xsl.../` to fetch raw XML.
- **10b5-1 Plans:** Check both `<aff10b5One>` and `<footnotes>`.
- **Form 4 Reporting Lag:** Insiders have 2 business days to file; Form 5 annual deferred reports can lag up to 45 days after fiscal year-end.
