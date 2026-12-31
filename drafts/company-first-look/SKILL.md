---
name: company-first-look
description: Pulls a company's last five fiscal years of GAAP financial statements, canonical quality and balance-sheet ratios, and latest SEC filing index directly from SEC EDGAR XBRL. Use whenever someone asks for a first look at a public company, a 5-year financial summary, GAAP numbers from the 10-K and 10-Q, or a clean starting pack before deeper diligence.
license: MIT
compatibility: Python 3.8+ (standard library only). Requires network access to sec.gov and data.sec.gov. No API keys required.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "0.1.0-draft"
  date: "2026-12-30"
---

# Company First Look

Before reading commentary or sell-side summaries, pull five years of GAAP numbers directly from SEC EDGAR XBRL. Every figure in the output carries its exact fiscal period, filing accession number, and as-of date.

## Inputs

- **Ticker or CIK** (e.g., `COST` or `0000909832`).
- **Contact User-Agent** (required by SEC EDGAR fair-access policy: `"YourName you@example.com"`). Pass via `--user-agent` or `SEC_USER_AGENT`. Never hardcode someone else's email.
- **Years** (default `5` annual 10-K fiscal periods).

## Step-by-Step Method

1. **Resolve the entity first.** Look up the ticker in `https://www.sec.gov/files/company_tickers.json` to get the canonical 10-digit zero-padded CIK.
2. **Fetch filing metadata.** Pull `https://data.sec.gov/submissions/CIK{cik}.json` for SIC code, fiscal year-end (`MMdd`), recent 10-K, 10-Q, DEF 14A, and 8-K filings with accession numbers and direct EDGAR URLs.
3. **Fetch XBRL company facts.** Pull `https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json`.
4. **Extract 5 annual GAAP periods via tag fallback chains** (all computed by script, never by eye):
   - Revenue: `RevenueFromContractWithCustomerExcludingAssessedTax`, `Revenues`, `SalesRevenueNet`, `RevenueFromContractWithCustomerIncludingAssessedTax`
   - Gross Profit: `GrossProfit` (or Revenue minus `CostOfGoodsAndServicesSold` / `CostOfRevenue`)
   - Operating Income: `OperatingIncomeLoss`
   - Net Income: `NetIncomeLoss`
   - Diluted EPS: `EarningsPerShareDiluted`
   - Operating Cash Flow: `NetCashProvidedByUsedInOperatingActivities`
   - CapEx: `PaymentsToAcquirePropertyPlantAndEquipment`
   - Cash & Short-Term Investments: `CashAndCashEquivalentsAtCarryingValue` + `ShortTermInvestments` / `MarketableSecuritiesCurrent`
   - Total Debt: `LongTermDebtNoncurrent` + `LongTermDebtCurrent` + `ShortTermBorrowings` (fallback `LongTermDebt`)
   - Stockholders' Equity: `StockholdersEquity`
   - Diluted Shares: `WeightedAverageNumberOfDilutedSharesOutstanding`
   - Depreciation & Amortization: `DepreciationDepletionAndAmortization` / `DepreciationAndAmortization`
   - Stock-Based Compensation: `ShareBasedCompensation`
5. **Compute canonical ratios** (labeled `calculated`):
   - `Gross Margin = Gross Profit / Revenue`
   - `Operating Margin = Operating Income / Revenue`
   - `Net Margin = Net Income / Revenue`
   - `Free Cash Flow (FCF) = Operating Cash Flow - CapEx`
   - `FCF Margin = FCF / Revenue`
   - `FCF Conversion = FCF / Net Income`
   - `Invested Capital = Total Debt + Stockholders' Equity - Cash & ST Investments`
   - `Pre-Tax ROIC = Operating Income / Invested Capital` (ending IC; note explicitly)
   - `ROE = Net Income / Stockholders' Equity`
   - `Net Debt = Total Debt - Cash & ST Investments`
   - `EBITDA (GAAP proxy) = Operating Income + D&A`
   - `Net Debt / EBITDA` (labeled `Net Cash` when negative)
   - `Multi-Year Revenue, FCF & Diluted Share Count CAGRs`

## Run the Script

```bash
python3 scripts/first_look.py COST --user-agent "Name you@example.com" --years 5
```

## Output Template

1. **Header:** Company name, ticker, CIK, SIC, fiscal year-end, as-of date, revenue XBRL tag matched.
2. **Claim labels:** Tag every number as `[reported]` (direct XBRL tag) or `[calculated]` (ratio/CAGR/FCF). Keep narrative commentary separate and tagged `[inferred]` or `[opinion]`.
3. **5-Year GAAP Summary Table** (annual 10-K periods, newest right, units clearly stated in $M and per-share).
4. **Quality, Cash-Flow & Balance-Sheet Ratios Table** (margins, FCF conversion, ROIC, ROE, Net Debt/EBITDA, SBC % of FCF, share CAGR).
5. **Latest Filings Index** (latest 10-K, 10-Q, DEF 14A, and 5 most recent 8-Ks with dates, item codes, and links).
6. **What We Could Not Verify:** List any missing XBRL tag, fiscal-year length quirks (52/53-week years), or items requiring manual 10-K footnote inspection (operating lease liabilities, non-GAAP adjustments, segment margins).

## Verification Checks

- Confirm every annual row matches a `10-K` (or `10-K/A`) filing with duration between 330 and 385 days.
- When multiple facts share the same period end, take the **most recently filed** value so restatements and reclassifications are respected.
- Re-check `FCF = OCF - CapEx` and `Gross Margin = Gross Profit / Revenue` from the printed table; always show GAAP before non-GAAP.

## Known Pitfalls

- **SEC EDGAR User-Agent & Rate Limit:** Every request must include a real `User-Agent: Name you@example.com` header and stay strictly under 10 requests/second (script enforces a 0.15s delay).
- **XBRL Tag Drift:** Companies switch GAAP tags across years. Always use ordered fallback chains and report which tag was matched.
- **52/53-Week Fiscal Years:** Retailers like Costco (`COST`) end their fiscal year on the Sunday closest to August 31; flag 53-week years before comparing YoY growth.
- **Restatements & Comparative Columns:** Older 10-K numbers can be revised in later 10-Ks; always pick the latest `filed` date per `end` date.
- **Financials & REITs:** Banks/insurers do not report standard Gross Profit, CapEx, or Invested Capital. Flag the SIC code and do not force industrial ROIC formulas onto banks.
