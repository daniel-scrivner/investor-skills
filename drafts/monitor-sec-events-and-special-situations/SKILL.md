---
name: monitor-sec-events-and-special-situations
description: Scans SEC EDGAR for high-signal corporate governance events (8-K Item 4.01 auditor changes, Item 4.02 restatements/non-reliance, Item 5.02 CEO/CFO changes, Item 5.07 shareholder votes, Item 1.01/2.01 M&A) for a specific company or scans EDGAR EFTS market-wide for live special situations (S-4, DEFM14A, SC TO-T tender offers, SC 13E3 going-private, Form 10-12B spin-offs). Use whenever someone asks for governance red flags, recent corporate events, or live special situations.
license: MIT
compatibility: Python 3.8+ (standard library only). Requires network access to sec.gov, data.sec.gov, and efts.sec.gov. No API keys required.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "0.1.0-draft"
  date: "2026-12-30"
---

# Monitor SEC Events and Special Situations

Recreates the SEC Corporate Events and Special Situations feeds using free SEC EDGAR submissions and EFTS full-text search. Surfaces red-flag governance events and live event-driven filings with exact accession numbers and direct EDGAR links.

## Inputs

- **Mode 1 — Company Event Scan:** Ticker or CIK (e.g., `COST`) + lookback days (default `730`).
- **Mode 2 — Market-Wide Special Situations Scan:** `--market` + form filter (default `S-4,DEFM14A,SC TO-T,SC 13E3,10-12B`) + lookback days (default `14`).
- **Contact User-Agent** (`--user-agent "Name you@example.com"` or `SEC_USER_AGENT`).

## Step-by-Step Method

1. **Company Mode:** Resolve CIK, pull `https://data.sec.gov/submissions/CIK{cik}.json`, and filter `8-K`/`8-K/A` filings by SEC Item code:
   - `4.01` — Changes in Registrant's Certifying Accountant (auditor change)
   - `4.02` — Non-Reliance on Previously Issued Financial Statements (restatement)
   - `5.02` — Departure/Election of Directors or Principal Officers
   - `5.07` — Submission of Matters to a Vote of Security Holders
   - `1.01` / `1.02` / `2.01` — Material Agreements / Termination / Acquisition or Disposition
   - `1.03` — Bankruptcy or Receivership
   - `2.06` — Material Impairments
   Also flag any company-level special-situation forms (`S-4`, `DEFM14A`, `SC TO-T`, `SC 13E3`, `10-12B`, `25-NSE`).
2. **Market-Wide Special Situations Mode:** Query `https://efts.sec.gov/LATEST/search-index?forms={forms}&dateRange=custom&startdt={start}&enddt={end}` to list newly filed mergers, merger proxies, tender offers, going-private transactions, and spin-off registrations.

## Run the Script

```bash
# Company governance & event scan
python3 scripts/sec_events.py --ticker COST --days 730 --user-agent "Name you@example.com"

# Market-wide live special situations (last 14 days)
python3 scripts/sec_events.py --market --days 14 --user-agent "Name you@example.com"
```

## Output Template

1. **Red-Flag Governance Check (`[reported]`):** Explicit YES/NONE counts for Auditor Changes (`4.01`), Non-Reliance/Restatements (`4.02`), Bankruptcy (`1.03`), Material Impairments (`2.06`).
2. **Event Timeline Table (`[reported]`):** Date, Form, Item Code(s), Human-Readable Label, Accession, Direct URL.
3. **Market-Wide Special Situations Table** (in `--market` mode): Date, Form, Deal Type, Issuer Name & CIK, Accession, Direct URL.
4. **What We Could Not Verify:** Deal spread/closing probability, regulatory antitrust status, and exact vote tallies inside Item 5.07 (open the linked 8-K for exact For/Against/Abstain counts).

## Verification Checks

- Confirm `4.01` and `4.02` are checked across the full lookback window, not just the latest 10 filings.
- Never assume an `8-K` with Item `5.02` is a firing—it covers routine board appointments, retirements, and executive comp changes too. Open the linked 8-K before characterizing it.

## Known Pitfalls

- **8-K Item 5.02 Noise:** Covers both sudden CFO resignations and routine director elections. Always read the filing text before labeling it a red flag.
- **EFTS Pagination & Rate Limits:** EFTS caps default hits per page; keep queries bounded to a 7–30 day window and respect SEC's 10 req/s cap.
