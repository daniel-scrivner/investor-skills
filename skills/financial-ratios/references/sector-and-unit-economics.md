# Sector-Specific Metrics & Market Risk (9 Canonical Ratios / Frameworks)

Standard EV/EBITDA and FCF break down for financials, REITs, BDCs, and early-stage SaaS. Always apply the sector-appropriate metrics below.

---

### 60. Bank Capital & Profitability (CET1, NIM, ROTE, Efficiency Ratio)
- **Formulas:**
  - `CET1 Ratio = Common Equity Tier 1 Capital / Risk-Weighted Assets (RWA)` (regulatory disclosure in 10-K/Call Report).
  - `Net Interest Margin (NIM) = Net Interest Income (FTE) / Average Earning Assets`.
  - `ROTE = Net Income Attributable to Common / Average Tangible Common Equity`.
  - `Efficiency Ratio = Non-Interest Expense / (Net Interest Income + Non-Interest Income)` (lower is better; ~50–60% is strong).
  - `NPL Ratio = Non-Performing Loans / Total Loans`.
- **GAAP / IFRS & XBRL Tags:** `us-gaap:InterestIncomeExpenseNet`, `us-gaap:NoninterestExpense`, `us-gaap:NoninterestIncome`, `us-gaap:ProvisionForLoanLeaseAndOtherLosses`; CET1 and RWA from Basel III regulatory capital footnote.
- **Interpretation:** Measures solvency buffer (CET1), spread economics (NIM), hard-equity compounding (ROTE), cost discipline (Efficiency), and credit quality (NPLs).
- **Pitfalls:** **Never use EV, EBITDA, or FCF for banks.** Always inspect **uninsured deposit share** and **unrealized HTM/AFS securities losses** relative to CET1/TCE.
- **Sector Caveats:** Applies to commercial banks, regional banks, and trust banks.

### 61. Insurance Underwriting & Float (Combined Ratio, Reserve Development, Float)
- **Formulas:**
  - `Combined Ratio = (Incurred Losses & LAE + Underwriting Expenses) / Net Earned Premiums = Loss Ratio + Expense Ratio`. (<100% = underwriting profit / negative cost of float; >100% = underwriting loss.)
  - `Insurance Float ≈ Loss & LAE Reserves + Unearned Premiums − Deferred Acquisition Costs (DAC) − Premiums Receivable`.
  - `Prior-Year Reserve Development`: favorable (release) vs. adverse (charge) disclosed in the loss-reserve triangle footnote.
- **GAAP / IFRS & XBRL Tags:** `us-gaap:PremiumsEarnedNet`, `us-gaap:PolicyholderBenefitsAndClaimsIncurredNet`, `us-gaap:DeferredPolicyAcquisitionCostAmortizationExpense`, `us-gaap:LiabilityForClaimsAndClaimsAdjustmentExpense`.
- **Interpretation:** Tests whether the insurer generates "better than free" float (<100% combined ratio across a full catastrophe cycle) and compounds book value safely.
- **Pitfalls:** **Never use EV/EBITDA for insurers.** A single benign catastrophe year makes weak underwriters look great—evaluate Combined Ratio over **5–10 years** and check reserve development for chronic under-reserving.
- **Sector Caveats:** Applies to P&C insurers and reinsurers; life insurers require embedded-value, RBC ratio, and spread-compression analysis.

### 62. REIT Cash Flow & Leverage (FFO, AFFO, P/AFFO, Debt / EBITDAre)
- **Formulas (NAREIT definitions):**
  - `FFO = GAAP Net Income + Real Estate D&A − Gains (plus Losses) on Sales of Real Estate + Real Estate Impairments`.
  - `AFFO = FFO − Recurring Maintenance CapEx − Leasing Commissions & Tenant Improvements − Straight-Line Rent Adjustments (+ non-cash SBC/debt-amortization adjustments as disclosed)`.
  - `P / AFFO = Share Price / AFFO per Diluted Share`; `Debt / EBITDAre = Net Debt / NAREIT EBITDAre`.
- **GAAP / IFRS & XBRL Tags:** Reconciled in MD&A Non-GAAP tables (not standardized GAAP tags; always verify reconciliation from `us-gaap:NetIncomeLoss` and `us-gaap:RealEstateDepreciationAndAmortization`).
- **Interpretation:** Real estate rarely depreciates economically on a straight-line GAAP schedule; AFFO is the true distributable Owner Earnings of a REIT.
- **Pitfalls:** AFFO is **not** strictly standardized by NAREIT—management can label recurring capex as "value-enhancing" to inflate AFFO! Always compare AFFO against actual `CFO − Total CapEx` and check **Same-Store NOI growth** and **Occupancy**.
- **Sector Caveats:** Mandatory for equity REITs; mortgage REITs (mREITs) behave like levered bond funds (use P/TBV, economic return, and funding spread).

### 63. BDC Valuation & Credit Quality (Price/NAV, NII Yield, Non-Accruals)
- **Formulas:**
  - `Price / NAV = Share Price / NAV per Share`.
  - `NII Yield (on Price) = Annualized Net Investment Income per Share / Share Price`; `NII Dividend Coverage = NII per Share / Regular Dividend per Share`.
  - `Non-Accrual Rate = Non-Accrual Loans at Fair Value (and at Cost) / Total Portfolio at Fair Value (and at Cost)`.
- **GAAP / IFRS & XBRL Tags:** Investment company Schedule of Investments & Statement of Operations (`us-gaap:InvestmentIncomeNet`, `us-gaap:NetAssetValuePerShare`).
- **Interpretation:** Tests whether the dividend is covered by recurring cash interest income (NII > 1.0x dividend), whether credit losses are eroding NAV, and whether the fee structure aligns with shareholders.
- **Pitfalls:** High **PIK (payment-in-kind) interest** inside NII is non-cash income from stressed borrowers—always compute **Cash NII ex-PIK**! Check external manager incentive-fee hurdles and whether unrealized losses are eroding NAV per share.
- **Sector Caveats:** Applies to Business Development Companies (BDCs) and private-credit funds.

### 64. SaaS Rule of 40 (GAAP & SBC-Adjusted)
- **Formula:** `Rule of 40 = YoY Revenue Growth (%) + Free Cash Flow Margin (%)` (or Operating Margin %). Always compute **both** Reported and **SBC-Adjusted** (`Rev Growth % + (FCF − SBC)/Rev %`).
- **GAAP / IFRS & XBRL Tags:** YoY `us-gaap:Revenues` growth + canonical FCF Margin (and SBC-adjusted FCF Margin).
- **Interpretation:** Balances growth vs. profitability for software businesses; ≥40% on an SBC-adjusted basis signals elite unit economics.
- **Pitfalls:** Non-GAAP Rule of 40 using unadjusted FCF (which adds back 15–25% SBC) creates an illusion of 40%+ performance while GAAP operating margins are deeply negative.
- **Sector Caveats:** Primary benchmark for B2B SaaS and cloud infrastructure.

### 65. Net Revenue Retention (NRR / NDR) & Gross Retention (GRR)
- **Formula:** `NRR = (Starting ARR + Expansion ARR − Contraction ARR − Churned ARR) / Starting ARR`; `GRR = (Starting ARR − Contraction ARR − Churned ARR) / Starting ARR` (capped at 100%).
- **GAAP / IFRS & XBRL Tags:** Non-GAAP KPI disclosed in 10-K/10-Q MD&A (no standard XBRL tag; verify exact cohort definition and whether it excludes small customers).
- **Interpretation:** `NRR > 110–120%` signals embedded expansion within existing accounts; `GRR > 90–95%` signals mission-critical stickiness.
- **Pitfalls:** Management frequently shifts cohort definitions (e.g., reporting NRR only for ">$100k customers" when SMB churn worsens) or stops disclosing NRR when it declines.
- **Sector Caveats:** Core moat indicator for subscription software, usage-based cloud platforms, and recurring data vendors.

### 66. SaaS Magic Number & LTV / CAC
- **Formula (Magic Number):** `(Current Quarter Subscription Revenue − Prior Quarter Subscription Revenue) × 4 / Prior Quarter GAAP Sales & Marketing Expense`. (≥0.75 efficient; ≥1.0 highly efficient.)
- **Formula (LTV / CAC):** `LTV = (ARPU × Gross Margin %) / Annual Churn Rate`; `CAC = Fully Loaded S&M Expense / New Customers Acquired`. Healthy target: `LTV / CAC ≥ 3.0x` with CAC Payback `<18–24 months`.
- **GAAP / IFRS & XBRL Tags:** Quarterly `us-gaap:Revenues` and `us-gaap:SellingAndMarketingExpense` (check capitalized sales commissions under ASC 606!).
- **Interpretation:** Measures return on go-to-market spend.
- **Pitfalls:** Using non-GAAP S&M (ex-SBC) or omitting implementation/onboarding losses overstates efficiency; LTV explodes toward infinity when churn is temporarily understated on young cohorts.
- **Sector Caveats:** Use for SaaS, fintech, and consumer subscription models; verify against GAAP operating margin trajectory.

### 67. Equity Beta (5-Year Monthly) & Sharpe / Max Drawdown
- **Formula (Beta):** `Cov(R_stock, R_market) / Var(R_market)` (standard convention: 5-year monthly total returns vs. broad equity benchmark).
- **Formula (Sharpe Ratio):** `(R_p − R_f) / σ_p` (annualized excess return per unit of volatility).
- **Formula (Max Drawdown):** `min_t ((Peak_to_Date − Price_t) / Peak_to_Date)`.
- **GAAP / IFRS & XBRL Tags:** Market-price return series (not a filing tag; always state window, frequency, and benchmark).
- **Interpretation:** Beta measures historical co-movement with market swings (used in CAPM cost of equity); Max Drawdown measures realized peak-to-trough capital loss.
- **Pitfalls:** **Volatility is not fundamental business risk.** Thinly traded microcaps look "low beta" merely due to stale pricing, while debt-free quality compounders can carry high beta. Never rely on raw regression beta blindly—check leverage, cyclicality, and industry unlevered beta.
- **Sector Caveats:** State whether beta is raw OLS or Blume-adjusted (`0.67 × raw + 0.33 × 1.0`).

### 68. Free Float % & Average Daily Dollar Volume (ADV)
- **Formula:** `Free Float % = (Total Common Shares − Insider/Strategic/Restricted/Treasury Shares) / Total Common Shares`; `ADV (USD) = Average Daily Share Volume × Share Price` (typically 20-day or 90-day average).
- **GAAP / IFRS & XBRL Tags:** Proxy statement (DEF 14A) beneficial ownership table + exchange volume data.
- **Interpretation:** Measures actual tradable liquidity and capacity to enter/exit a position without moving the market.
- **Pitfalls:** Low-float stocks experience violent squeeze/air-pocket volatility and can be excluded from major indices; high share volume on a $1 stock can still mean tiny dollar liquidity (always use **dollar** ADV, not share volume).
- **Sector Caveats:** Essential pre-trade capacity check for small-cap, micro-cap, and international equities.
