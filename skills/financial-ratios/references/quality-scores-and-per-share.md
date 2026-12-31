# Quality Scores, Per-Share & Productivity Metrics (10 Canonical Ratios)

Pair composite scores with underlying statement inspection—never rely on a score blindly.

---

### 50. Diluted Earnings Per Share (Diluted EPS)
- **Formula:** `(GAAP Net Income Attributable to Common − Preferred Dividends + Dilutive Convertible Interest After-Tax) / Weighted-Average Diluted Common Shares`.
- **GAAP / IFRS & XBRL Tags:** `us-gaap:EarningsPerShareDiluted`, `us-gaap:WeightedAverageNumberOfDilutedSharesOutstanding`; `ifrs-full:DilutedEarningsLossPerShare`.
- **Interpretation:** Bottom-line accounting profit per fully diluted share.
- **Pitfalls:** When a company reports a **net loss**, GAAP anti-dilution rules force Diluted EPS to equal Basic EPS—hiding massive option/RSU/warrant overhangs! Always inspect the diluted-securities footnote for anti-dilutive shares excluded from the count.
- **Sector Caveats:** Always adjust historical per-share series for stock splits and reverse splits.

### 51. Book Value & Tangible Book Value per Share (BVPS / TBVPS)
- **Formula:** `BVPS = (Total Stockholders' Equity − Preferred Equity) / Spot Basic Common Shares`; `TBVPS = (Common Equity − Goodwill − Other Intangibles) / Spot Basic Common Shares`.
- **GAAP / IFRS & XBRL Tags:** `us-gaap:StockholdersEquity`, `us-gaap:PreferredStockValue`, `us-gaap:Goodwill`, `us-gaap:IntangibleAssetsNetExcludingGoodwill`, `dei:EntityCommonStockSharesOutstanding`.
- **Interpretation:** Accounting net worth (total and hard-asset) per share.
- **Pitfalls:** Using weighted-average shares instead of spot period-end shares creates mismatch after equity issuances or buybacks; AOCI unrealized bond losses swing BVPS sharply for banks and insurers.
- **Sector Caveats:** Key compounding tracker for **banks, insurers, and Berkshire-style conglomerates** (track TBVPS + dividends growth over 5–10 years).

### 52. Revenue CAGR (Compound Annual Growth Rate)
- **Formula:** `(Revenue_t / Revenue_{t-n})^(1/n) − 1` (typically 3-year or 5-year historical; forward judgments capped at 5 years).
- **GAAP / IFRS & XBRL Tags:** Multi-year series of `us-gaap:Revenues`.
- **Interpretation:** Smoothed annual top-line compounding rate.
- **Pitfalls:** **Endpoint sensitivity** (starting from a recession trough or ending at a cyclical peak distorts the rate); fails to distinguish **organic growth** from **acquired (M&A) growth** or **FX tailwinds**. Always check organic constant-currency growth in MD&A.
- **Sector Caveats:** For serial acquirers, separate organic CAGR from total CAGR to avoid mistaking roll-up leverage for underlying demand.

### 53. Effective Tax Rate (ETR)
- **Formula:** `Income Tax Expense / Income Before Income Taxes`.
- **GAAP / IFRS & XBRL Tags:** `us-gaap:IncomeTaxExpenseBenefit` / `us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest`.
- **Interpretation:** Actual accounting tax burden on pretax profits.
- **Pitfalls:** Wildly distorted by losses, R&D tax credits, SBC windfall tax benefits (ASU 2016-09), and deferred-tax valuation-allowance releases. Compare GAAP ETR against **Cash Taxes Paid / Pretax Income** (`us-gaap:IncomeTaxesPaidNet`) and inspect the statutory-to-effective tax-rate reconciliation table in the tax footnote.
- **Sector Caveats:** REITs and partnerships (MLPs) pay minimal entity-level corporate tax by statute.

### 54. Income Quality Ratio (CFO / Net Income)
- **Formula:** `Operating Cash Flow (CFO) / GAAP Net Income`.
- **GAAP / IFRS & XBRL Tags:** `us-gaap:NetCashProvidedByUsedInOperatingActivities` / `us-gaap:NetIncomeLoss`.
- **Interpretation:** Quick check on whether accounting profits are backed by real cash. Over a multi-year window, healthy businesses typically average ≥1.0x.
- **Pitfalls:** Single-year distortions from working-capital swings or one-off tax refunds; SBC add-backs inflate CFO relative to Net Income—compute `(CFO − SBC) / Net Income` for high-SBC firms. Persistent `<0.8x` over 3+ years warrants a deep forensic audit.
- **Sector Caveats:** Not meaningful when Net Income is negative or near zero; not applicable to banks.

### 55. Sloan Accrual Ratio (Balance-Sheet & Cash-Flow Forms)
- **Formula (Cash-Flow Form — preferred):** `(Net Income − CFO − CFI) / Average Total Assets` (or operating-only form: `(Net Income − CFO) / Average Total Assets`).
- **GAAP / IFRS & XBRL Tags:** `us-gaap:NetIncomeLoss`, `us-gaap:NetCashProvidedByUsedInOperatingActivities`, `us-gaap:NetCashProvidedByUsedInInvestingActivities`, avg(`us-gaap:Assets`).
- **Interpretation:** Quantifies the non-cash accrual component of earnings (Sloan 1996). Accrual-heavy earnings (`>+5%` to `+10%` of assets) systematically mean-revert and underperform cash-backed earnings.
- **Pitfalls:** M&A cash outflows inside CFI distort the total-accrual form—use the operating-accrual form `(NI − CFO) / Avg Assets` when acquisitions are large.
- **Sector Caveats:** Not applicable to banks or insurers.

### 56. Piotroski F-Score (0–9 Fundamental Health Score)
- **Formula:** Sum of 9 binary (1 or 0) year-over-year signals across three pillars:
  - *Profitability (4):* (1) `ROA > 0`; (2) `CFO > 0`; (3) `ΔROA > 0`; (4) `CFO > Net Income` (accruals check).
  - *Leverage / Liquidity / Dilution (3):* (5) `ΔLong-Term Debt / Avg Assets < 0`; (6) `ΔCurrent Ratio > 0`; (7) `No net new common shares issued`.
  - *Operating Efficiency (2):* (8) `ΔGross Margin > 0`; (9) `ΔAsset Turnover > 0`.
- **GAAP / IFRS & XBRL Tags:** Uses canonical ROA, CFO, Net Income, LT Debt, Total Assets, Current Ratio, Diluted/Basic Shares, Gross Margin, Asset Turnover.
- **Interpretation:** Designed by Joseph Piotroski (2000) to separate strengthening value stocks (**7–9**) from deteriorating value traps (**0–3**).
- **Pitfalls:** Mechanical YoY binary thresholds penalize tiny normal fluctuations (e.g., issuing 0.1% shares for employee plans or a 1 bp margin dip). Treat as a screening triage tool, never a standalone buy/sell signal.
- **Sector Caveats:** **Not applicable to banks or insurers** (unclassified balance sheets lack Current Ratio and standard Gross Margin).

### 57. Altman Z-Score & Z''-Score (Distress Risk)
- **Formula (Original Public Manufacturing Z):** `1.2(WC/TA) + 1.4(RE/TA) + 3.3(EBIT/TA) + 0.6(MVE/TL) + 1.0(Sales/TA)`. Zones: `>2.99` Safe, `1.81–2.99` Grey, `<1.81` Distress.
- **Formula (Non-Manufacturing / Emerging Markets Z''):** `6.56(WC/TA) + 3.26(RE/TA) + 6.72(EBIT/TA) + 1.05(BVE/TL)`. Zones: `>2.60` Safe, `1.10–2.60` Grey, `<1.10` Distress.
- **GAAP / IFRS & XBRL Tags:** Working Capital, `us-gaap:RetainedEarningsAccumulatedDeficit`, `us-gaap:OperatingIncomeLoss`, `us-gaap:Assets`, Market Cap, `us-gaap:Liabilities`, `us-gaap:Revenues`.
- **Interpretation:** Multivariate bankruptcy-risk indicator combining liquidity, cumulative profitability, operating return, leverage, and asset turnover.
- **Pitfalls:** Negative-working-capital compounders and buyback-heavy firms (low retained earnings) trigger false distress alarms. Always verify against actual debt maturities, cash on hand, and interest coverage.
- **Sector Caveats:** **Never apply to banks, insurers, REITs, or BDCs.** Use `Z''` rather than original `Z` for software, services, and retail.

### 58. Graham Number & Net Current Asset Value (NCAV / Net-Net)
- **Formula (Graham Number):** `sqrt(22.5 × TTM Diluted EPS × Book Value per Share)` (undefined when EPS ≤ 0 or BVPS ≤ 0).
- **Formula (NCAV):** `Current Assets − Total Liabilities − Preferred Stock`; `P / NCAV = Market Cap / NCAV`.
- **GAAP / IFRS & XBRL Tags:** `us-gaap:EarningsPerShareDiluted`, BVPS, `us-gaap:AssetsCurrent`, `us-gaap:Liabilities`, `us-gaap:PreferredStockValue`.
- **Interpretation:** Deep-value defensive anchors from Benjamin Graham: Graham Number implies a ceiling of `P/E × P/B ≤ 22.5`; trading below `0.67 × NCAV` is a classic "net-net" liquidation bargain.
- **Pitfalls:** Graham Number systematically undervalues capital-light, high-ROIC compounders; modern net-nets are frequently cash-burning biotechs or governance-impaired microcaps whose cash will evaporate before liquidation.
- **Sector Caveats:** Applicable only to asset-backed non-financials; check cash-burn rate and insider alignment on any NCAV candidate.

### 59. Revenue & Operating Profit per Employee
- **Formula:** `Revenue per Employee = Revenue (LTM or FY) / Period-End Employees`; `Operating Profit per Employee = GAAP Operating Income / Period-End Employees`. (Use average headcount if disclosed and headcount shifted materially; Net Income per employee only when labeled.)
- **GAAP / IFRS & XBRL Tags:** `us-gaap:Revenues`, `us-gaap:OperatingIncomeLoss` / 10-K Item 1 human-capital headcount disclosure (not standardized in XBRL—always state the headcount date and whether contractors/part-time workers are excluded).
- **Interpretation:** Organizational leverage, culture discipline, and unit economics per person. Rising profit per employee signals genuine scalability; falling profit per employee despite rising revenue signals organizational bloat.
- **Pitfalls:** Heavy outsourcing/contractors artificially inflate per-employee numbers; completely ignores capital intensity (an oil refiner has huge revenue/employee solely due to massive physical capital). Always pair with ROIC and compare within one industry over time.
- **Sector Caveats:** Especially informative in software, financial services, marketplaces, and specialty engineering.
