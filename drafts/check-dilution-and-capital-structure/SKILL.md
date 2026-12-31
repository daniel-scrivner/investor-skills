---
name: check-dilution-and-capital-structure
description: Audits a public company's share-count dilution, stock-based compensation burden, buyback vs. issuance record, cash runway, debt load, and SEC shelf/offering overhang (S-3, S-3ASR, 424B5, S-1), computing a transparent 0-100 Dilution Risk Score from free SEC EDGAR data. Use whenever someone asks about dilution risk, SBC creep, cash burn/runway, or equity overhang.
license: MIT
compatibility: Python 3.8+ (standard library only). Requires network access to sec.gov and data.sec.gov. No API keys required.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "0.1.0-draft"
  date: "2026-12-30"
---

# Check Dilution and Capital Structure

Recreates the core quantitative dilution intelligence of commercial SEC APIs using only free SEC EDGAR XBRL and filing submissions—with an open, auditable 0–100 score instead of a black box.

## Inputs

- **Ticker or CIK** (e.g., `COST`).
- **Contact User-Agent** (`--user-agent "Name you@example.com"` or `SEC_USER_AGENT`).

## Step-by-Step Method

1. **Resolve CIK** and pull `submissions/CIK{cik}.json` + `api/xbrl/companyfacts/CIK{cik}.json`.
2. **Pull 5-year capital-structure XBRL series:** Basic & diluted shares, SBC, buybacks, issuance proceeds, Cash + ST Investments, OCF, CapEx, FCF.
3. **Scan recent 3 years of EDGAR submissions for offering/dilution forms:** `S-3`, `S-3ASR`, `F-3`, `424B5`, `424B3`, `424B4`, `S-1`, `F-1`, and 8-Ks with Items `3.01` (delisting notice), `3.02` (unregistered equity sales), `3.03` (security-holder rights changes).
4. **Compute the transparent 0–100 Dilution Risk Score** (`[calculated]`, higher = higher dilution risk):
   - **Share Count CAGR (0–30 pts):** ≤0% = 0; 0–1% = 5; 1–3% = 15; 3–6% = 22; >6% = 30.
   - **SBC Burden vs. FCF (0–25 pts):** FCF ≤ 0 with SBC > 0 = 25; SBC/FCF < 5% = 0; 5–15% = 8; 15–30% = 16; >30% = 25.
   - **Cash Runway / Self-Funding (0–25 pts):** FCF > 0 = 0; FCF < 0 & runway >36m = 8; 18–36m = 15; 12–18m = 20; <12m = 25.
   - **Shelf / Offering / 3.01–3.02 Overhang (0–20 pts):** Active non-ASR shelf/offering in 24m (+10; WKSI `S-3ASR` alone = +4); 8-K Item 3.01/3.02 in 24m (+10).
   - **Band:** 0–20 Low, 21–45 Moderate, 46–70 Elevated, 71–100 High.

## Run the Script

```bash
python3 scripts/dilution_check.py COST --user-agent "Name you@example.com"
```

## Output Template

1. **Dilution Risk Score (0–100)** + Band + exact 4-component point breakdown (`[calculated]`).
2. **5-Year Share Count, SBC, Buyback & Issuance Table** (`[reported]` & `[calculated]`).
3. **Cash, Burn & Runway Check**.
4. **Shelf Registrations, Prospectus Supplements & 8-K Items 3.01/3.02/3.03** (last 3 years, with EDGAR URLs).
5. **What We Could Not Verify:** Warrant reset/ratchet terms, convertible bond conversion prices, lockup expiry dates, and ROFR clauses (link exact 10-K/S-3 URLs to inspect).

## Verification Checks

- Confirm diluted shares ≥ basic shares; if Net Income < 0, flag the GAAP anti-dilution exclusion rule.
- Distinguish WKSI `S-3ASR` shelves (often used for routine investment-grade debt) from distressed equity shelves.

## Known Pitfalls

- **GAAP Anti-Dilution Rule:** Loss-making companies exclude options/convertibles from GAAP diluted shares.
- **WKSI `S-3ASR` Shelves:** Check whether `424B5` supplements under an `S-3ASR` are debt notes vs. equity.
