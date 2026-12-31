---
name: factor-exposure-and-return-decomposition
description: Runs a live Fama-French 5-Factor + Momentum (6-factor) OLS regression on any US stock using free Ken French Data Library daily factor returns and Yahoo Finance (public v8 chart JSON, adjclose) daily equity prices (zero API keys, zero paid feeds). Outputs factor betas, t-statistics, R-squared, annualized idiosyncratic alpha, cumulative factor vs. stock-specific return attribution, and liquid ETF hedge candidates. Use whenever someone asks why a stock moved, what factors drive its return, or how to hedge its factor exposure.
license: MIT
compatibility: Python 3.8+ (standard library only; no numpy required). Requires network access to mba.tuck.dartmouth.edu and query1.finance.yahoo.com. No API keys required.
metadata:
  author: Daniel Scrivner, danielscrivner.com
  version: "0.1.0-draft"
  date: "2026-12-30"
---

# Factor Exposure and Return Decomposition

Estimates factor loadings, decomposes returns and suggests factor hedges using the gold-standard academic **Ken French Data Library** (Fama-French 5 Factors + Carhart Momentum) and free **Yahoo Finance (public v8 chart JSON, adjclose)** daily prices—zero API keys, zero black-box risk models.

## Inputs

- **US Ticker** (e.g., `COST`).
- **Lookback trading days** (default `252`, ~1 year; supports `126` to `1260`).

## Step-by-Step Method

1. **Download daily Fama-French 5 Factors** (`Mkt-RF`, `SMB`, `HML`, `RMW`, `CMA`, `RF`) from `https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_5_Factors_2x3_daily_CSV.zip`.
2. **Download daily Momentum factor** (`Mom`) from `https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Momentum_Factor_daily_CSV.zip`.
3. **Download daily stock prices** from `https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?range=5y&interval=1d` and compute daily simple returns `r_t = P_t / P_{t-1} - 1`.
4. **Align overlapping trading dates** across the stock and all 6 factors (taking the latest `N` overlapping trading days) and compute daily excess return `y_t = r_t - RF_t`.
5. **Run exact OLS regression** (`y = alpha + b_mkt*(Mkt-RF) + b_smb*SMB + b_hml*HML + b_rmw*RMW + b_cma*CMA + b_mom*Mom + eps`) in pure Python:
   - Compute coefficients (betas), standard errors, t-statistics, `R²`, Adjusted `R²`, residual volatility (annualized), and annualized idiosyncratic alpha (`alpha_daily * 252`).
   - **Return Attribution (`[calculated]`):** Decompose total excess return over the window into each factor's exact additive contribution (`beta_k * sum(factor_k)`) plus idiosyncratic alpha.
   - **Liquid ETF Hedge Map:** Suggest liquid ETF proxies for statistically significant factor exposures (`|t| >= 2.0`): `Mkt-RF -> SPY`, `SMB -> IWM vs SPY`, `HML -> IWD vs IWF`, `RMW -> QUAL`, `Mom -> MTUM`.

## Run the Script

```bash
python3 scripts/factor_decomp.py COST --days 252
```

## Output Template

1. **Window & Data Provenance:** Exact overlapping date range (noting Ken French's latest available date), observation count `N`, `R²`, annualized alpha, and annualized idiosyncratic volatility (`[calculated]`).
2. **6-Factor Loadings & Attribution Table (`[calculated]`):** Factor, Beta, t-stat, Significant? (`|t| >= 2`), Factor Cumulative Return, Contribution to Stock Excess Return.
3. **Hedge Candidates (`[inferred]`):** Liquid ETF proxies for statistically significant exposures.
4. **What We Could Not Verify:** Intraday factor moves, sector/industry-specific Barra factors (Ken French 6-factor is style + market, not sector-neutralized), and the most recent 1–2 months if Ken French's monthly update has not yet posted.

## Verification Checks

- Confirm the sum of all factor contributions plus idiosyncratic alpha equals the stock's cumulative excess return over the exact overlapping window (additive reconciliation).
- Check `|t| >= 2.0` before acting on any style beta; noisy betas with `|t| < 1.5` should not be hedged.

## Known Pitfalls

- **Ken French Update Lag:** Ken French updates daily factor ZIPs monthly (typically 1–2 months behind today). Always display the exact `start_date` to `end_date` of the overlapping regression window!
- **Percent vs. Decimal Units:** Ken French CSV values are in *percent* (e.g., `0.45` = 0.45% = `0.0045`). Divide by 100 before regressing against decimal stock returns.
- **Total Return vs. Price Return:** Yahoo Finance (public v8 chart JSON, adjclose) daily closes are split-adjusted; verify dividend adjustment if comparing high-yield stocks over multi-year windows.
