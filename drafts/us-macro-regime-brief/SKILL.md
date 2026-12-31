---
name: us-macro-regime-brief
description: Pulls a live US Macro High-Signal Pack directly from free, zero-key official Tier-1 public APIs (BLS Public API v1 for CPI, Core CPI, Unemployment, Nonfarm Payrolls, PPI; NY Fed API for Effective Fed Funds Rate; U.S. Treasury Daily Yield Curve CSV for 3M/2Y/10Y/30Y yields and 10Y-2Y spread; World Bank WDI for Real GDP growth) and classifies the current US macro regime on a transparent Growth x Inflation 4-quadrant framework. Use whenever someone asks for a US macro briefing, regime check, yield-curve backdrop, or macro context for equities.
license: MIT
compatibility: Python 3.8+ (standard library only). Requires network access to api.bls.gov, markets.newyorkfed.org, home.treasury.gov, and api.worldbank.org. No API keys required.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "0.1.0-draft"
  date: "2026-12-30"
---

# US Macro Regime Brief

Builds a live US macro pack and regime classification using official Tier-1 primary government APIs—zero API keys, zero paid feeds:
- **Bureau of Labor Statistics (BLS v1 API):** `https://api.bls.gov/publicAPI/v1/timeseries/data/` (`CUSR0000SA0` Headline CPI, `CUSR0000SA0L1E` Core CPI, `LNS14000000` Unemployment Rate, `CES0000000001` Nonfarm Payrolls, `WPSFD4` Final Demand PPI)
- **Federal Reserve Bank of New York:** `https://markets.newyorkfed.org/api/rates/unsecured/effr/last/150.json` (Effective Fed Funds Rate `EFFR`)
- **U.S. Department of the Treasury:** `https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/{YEAR}/all?type=daily_treasury_yield_curve&field_tdr_date_value={YEAR}&page&_format=csv` (3M, 2Y, 10Y, 30Y Treasury yields & 10Y–2Y / 10Y–3M spreads)
- **World Bank WDI:** `https://api.worldbank.org/v2/country/USA/indicator/NY.GDP.MKTP.KD.ZG?format=json` (Real GDP annual growth)

## Inputs

- None required (optional `--json` for machine-readable output). Zero API keys.

## Step-by-Step Method

1. **Fetch all 4 official endpoints** and normalize latest observation dates, YoY % changes (for CPI, Core CPI, Payrolls, PPI), and 6-month deltas (for Unemployment, EFFR, 10Y–2Y spread, Core CPI YoY trend).
2. **Classify the US Macro Regime** (`[calculated]`):
   - **Growth Signal:** `Expanding` if Nonfarm Payrolls YoY ≥ 1.0% and Unemployment 6m change ≤ +0.3pp; `Slowing` otherwise (or `Contracting` if Payrolls YoY < 0%).
   - **Inflation Signal:** `Cooling / Near Target` if Core CPI YoY ≤ 2.7% or falling over the last 6 months; `Elevated / Sticky` if Core CPI YoY > 2.7% and flat/rising over the last 6 months.
   - **4-Quadrant Regime:** Goldilocks (Expanding + Cooling), Reflation (Expanding + Elevated), Stagflation (Slowing + Elevated), Disinflationary Slowdown (Slowing + Cooling).
   - **Yield Curve State:** `Inverted` if 10Y–2Y < 0; `Normal (Positive Slope)` if ≥ 0.

## Run the Script

```bash
python3 scripts/macro_regime.py
```

## Output Template

1. **Current US Macro Regime Banner (`[calculated]`):** Quadrant, Growth Signal, Inflation Signal, Policy Rate (EFFR), Yield Curve State, As-Of Date.
2. **Official Tier-1 High-Signal Table (`[reported]` + `[calculated]`):** Indicator, Series/Source, Latest Obs Date, Latest Value, YoY %, 6m Delta.
3. **What We Could Not Verify:** Quarterly BEA Real GDP advance estimate (World Bank WDI is annual; add BEA/FRED if accessible), ICE BofA High-Yield OAS credit spreads, and upcoming FOMC/BLS release calendar dates.

## Verification Checks

- Confirm every indicator displays its exact primary-source observation period (BLS monthly series typically lag 2–5 weeks; Treasury & NY Fed EFFR update daily).
- Check that `10Y - 2Y` spread matches `10Y yield - 2Y yield` to 2 decimal places.

## Known Pitfalls

- **BLS v1 Daily Rate Limit:** Unregistered BLS v1 allows 25 queries/day (10 years/query, up to 25 series per POST)—our script batches all 5 BLS series into **1 single POST request**.
- **Year Rollover on Treasury CSV:** Early in January, the new calendar year's CSV may have few rows; fall back to `year - 1` if empty.
