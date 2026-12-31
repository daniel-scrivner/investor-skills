# Valuation Multiples & Enterprise Size (14 Canonical Ratios)

All definitions align with GAAP/IFRS primary statements and canonical basis-matching rules.

---

### 1. Market Capitalization (Market Cap)
- **Formula:** `Share Price × Diluted Common Shares Outstanding` (summed across all economic common share classes).
- **GAAP / IFRS & XBRL Tags:** Cover-page shares outstanding (`dei:EntityCommonStockSharesOutstanding`) for spot basic; diluted share count from EPS footnote or latest 10-Q/10-K (`us-gaap:WeightedAverageNumberOfDilutedSharesOutstanding`; `ifrs-full:DilutedEarningsLossPerShare` denominator). For spot valuation, add in-the-money options/RSUs/convertibles (treasury-stock method) to basic shares.
- **Interpretation:** Market value of the equity claim alone—not the total business.
- **Pitfalls:** Missing secondary share classes (e.g., Class B super-voting shares not listed on an exchange, or UP-C LLC units); using stale weighted-average shares after a large offering or buyback; ignoring deeply in-the-money convertibles.
- **Sector Caveats:** For ADRs, verify the ADR-to-ordinary share ratio before multiplying.

### 2. Enterprise Value (EV)
- **Formula:** `Market Cap + Total Debt (incl. Finance Leases) + Preferred Stock + Non-Controlling Interest (Minority Interest) − Unrestricted Cash & Equivalents − Short-Term Marketable Investments`
- **GAAP / IFRS & XBRL Tags:** `us-gaap:LongTermDebtAndCapitalLeaseObligations`, `us-gaap:ShortTermBorrowings`, `us-gaap:DebtCurrent`, `us-gaap:PreferredStockValue`, `us-gaap:MinorityInterest`, `us-gaap:CashAndCashEquivalentsAtCarryingValue`, `us-gaap:ShortTermInvestments` (IFRS: `ifrs-full:Borrowings`, `ifrs-full:NoncontrollingInterests`, `ifrs-full:CashAndCashEquivalents`).
- **Interpretation:** Theoretical takeover price of the core operating business paid to all capital providers, net of freely available cash.
- **Pitfalls:** Subtracting **restricted cash** (wrong—never subtract); forgetting unfunded pension deficits or contingent earnouts when material; mismatching operating lease liabilities with EBITDA (exclude operating leases by default; include only if EBITDA is pre-rent / EBITDAR). Subtract separable non-operating assets (e.g., equity-method stakes) only when valued separately (such as in an NAV build) and disclose explicitly.
- **Sector Caveats:** **Meaningless for banks and insurers** because deposits/float are operating liabilities, not financing debt.

### 3. Net Asset Value (NAV) & Price / NAV
- **Formula:** `NAV = Fair Value of Total Assets − Total Liabilities − Preferred Claims`; `NAV per Share = NAV / Diluted Shares`; `Premium / (Discount) to NAV = (Share Price / NAV per Share) − 1`.
- **GAAP / IFRS & XBRL Tags:** Investment companies/BDCs report NAV directly in footnotes/highlights (`us-gaap:NetAssetValuePerShare`); for REITs/holding companies, NAV is built from appraised/cap-rate asset values minus debt at fair value.
- **Interpretation:** Liquidation or sum-of-the-parts net worth per share. Persistent discounts often reflect fees, governance friction, trapped tax liabilities, or illiquid marks.
- **Pitfalls:** Trusting stale private-asset marks (Level 3 fair values) at face value; ignoring embedded capital-gains taxes or capitalized management fees; comparing market price to an outdated quarter-end NAV.
- **Sector Caveats:** Primary valuation anchor for BDCs, closed-end funds, investment trusts, holding companies, and asset-heavy REITs.

### 4. Price-to-Earnings (P/E — Trailing / TTM)
- **Formula:** `Share Price / TTM Diluted GAAP EPS` (equivalently `Market Cap / TTM GAAP Net Income Attributable to Common`).
- **GAAP / IFRS & XBRL Tags:** `us-gaap:EarningsPerShareDiluted`, `us-gaap:NetIncomeLossAvailableToCommonStockholdersBasic`; `ifrs-full:DilutedEarningsLossPerShare`.
- **Interpretation:** Dollars paid per dollar of trailing equity earnings. Inverse is Earnings Yield (`E/P`).
- **Pitfalls:** Meaningless (`n/m`) when EPS ≤ 0; distorted by one-time gains, tax-valuation allowance releases, or mark-to-market equity-portfolio swings (ASC 321); ignores capital structure (high-debt firms can look "cheap" on P/E).
- **Sector Caveats:** Cyclicals look cheapest (lowest P/E) at peak earnings and most expensive at trough earnings—always pair with mid-cycle EPS.

### 5. Forward P/E (NTM P/E)
- **Formula:** `Share Price / Next-12-Months (NTM) Expected Diluted EPS`.
- **GAAP / IFRS & XBRL Tags:** Denominator is consensus or analyst forecast (not a GAAP filing tag; always label source, date, and GAAP vs. non-GAAP basis).
- **Interpretation:** What the market pays for near-term expected earnings power.
- **Pitfalls:** Mixing GAAP trailing P/E with non-GAAP forward consensus (which strips SBC and restructuring), creating an artificial appearance of multiple compression.
- **Sector Caveats:** High-growth and turnaround businesses rely on NTM estimates, which carry systematic sell-side optimism bias.

### 6. PEG Ratio (Price / Earnings-to-Growth)
- **Formula:** `Forward P/E / Expected Annualized EPS Growth Rate (%)` (e.g., P/E of 20 ÷ 20% growth = 1.0x; use a 3–5 year CAGR, capped at 5 years).
- **GAAP / IFRS & XBRL Tags:** Derived from P/E and forecast EPS CAGR (label basis and horizon).
- **Interpretation:** Heuristic adjusting P/E for growth. Below 1.0x is traditionally flagged as cheap relative to growth, above 2.0x as rich—subject to ROIC and risk.
- **Pitfalls:** Completely ignores **ROIC, capital intensity, balance-sheet risk, and growth duration**. Two firms growing EPS at 15% deserve wildly different multiples if one needs 80% reinvestment and the other needs 20%. Invalid when growth ≤ 0.
- **Sector Caveats:** Misleading for mature cash cows (low growth, high payout) and cyclicals rebounding off a depressed base.

### 7. EV / EBITDA
- **Formula:** `Enterprise Value / EBITDA` (same period: LTM or NTM). `EBITDA = Operating Income (EBIT) + Depreciation + Amortization`.
- **GAAP / IFRS & XBRL Tags:** `us-gaap:OperatingIncomeLoss` + `us-gaap:DepreciationDepletionAndAmortization` (or Cash Flow Statement D&A: `us-gaap:DepreciationAndAmortization`); IFRS: `ifrs-full:ProfitLossFromOperatingActivities` + `ifrs-full:DepreciationAndAmortisationExpense`.
- **Interpretation:** Capital-structure-neutral proxy for pre-tax operating cash-flow multiple.
- **Pitfalls:** Ignores **maintenance capex**, working-capital absorption, cash taxes, and SBC. Management "Adjusted EBITDA" frequently adds back recurring cash costs. Under IFRS 16, rent moves into D&A and interest, inflating EBITDA—so EV must include lease liabilities to stay consistent.
- **Sector Caveats:** **Do not use for banks or insurers.** Poor for capital-intensive industries (airlines, telecom, mining, semis) unless paired with EV/EBIT or EV/(EBITDA − CapEx).

### 8. EV / EBIT
- **Formula:** `Enterprise Value / GAAP Operating Income (EBIT)`.
- **GAAP / IFRS & XBRL Tags:** `us-gaap:OperatingIncomeLoss`; `ifrs-full:ProfitLossFromOperatingActivities`.
- **Interpretation:** Cleaner than EV/EBITDA for comparing businesses with different capital intensity because D&A approximates maintenance capital consumption.
- **Pitfalls:** Distorted by heavy acquisition-related intangible amortization (which is non-cash and non-replacement) vs. organic peers; check EBITA alongside EBIT for serial acquirers.
- **Sector Caveats:** Preferred over EV/EBITDA for industrials, manufacturing, retail, and asset-heavy operators; not applicable to banks/insurers.

### 9. EV / Sales (EV / Revenue)
- **Formula:** `Enterprise Value / Revenue` (LTM or NTM).
- **GAAP / IFRS & XBRL Tags:** `us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax` or `us-gaap:Revenues`; `ifrs-full:Revenue`.
- **Interpretation:** Multiple of top-line scale. Economically meaningful only when anchored to long-run steady-state operating margin (`EV/Sales = (EV/EBIT) × EBIT Margin`).
- **Pitfalls:** Comparing EV/Sales across businesses with different gross margins or revenue recognition (gross GMV vs. net take-rate revenue) is invalid.
- **Sector Caveats:** Useful for unprofitable high-growth software or distressed turnarounds, but always convert to an implied steady-state EV/EBIT or EV/FCF.

### 10. EV / Free Cash Flow (EV / FCFF)
- **Formula:** `Enterprise Value / Unlevered Free Cash Flow (FCFF)`.
- **GAAP / IFRS & XBRL Tags:** EV / `[CFO + Interest Paid × (1 − Tax Rate) − CapEx]`. See `cash-flow-and-capital-allocation.md` for exact XBRL tags.
- **Interpretation:** Years of unlevered cash generation required to pay back the entire enterprise claim. Inverse is Firm FCF Yield.
- **Pitfalls:** Dividing EV by *levered* FCF (`CFO − CapEx`) is a basis mismatch. Single-year FCF can be depressed by temporary growth capex or inflated by deferred capex / working-capital Liquidation.
- **Sector Caveats:** Not applicable to banks, insurers, or BDCs. For growth-capex-heavy businesses, separate maintenance vs. growth capex.

### 11. EV / Invested Capital (EV / IC)
- **Formula:** `Enterprise Value / Invested Capital` (ending balance-sheet IC aligned with valuation date).
- **GAAP / IFRS & XBRL Tags:** `Invested Capital = Total Equity + Total Debt + Finance Leases − Excess Cash` (including goodwill; also show ex-goodwill when M&A is material).
- **Interpretation:** Market valuation of the operating assets relative to capital invested. In steady state, `EV/IC > 1.0x` only if expected `ROIC > WACC`.
- **Pitfalls:** Sensitive to historical-cost accounting, write-downs, and internally generated intangibles (R&D/brand expensed rather than capitalized).
- **Sector Caveats:** Powerful cross-check alongside ROIC for industrials, serial acquirers, and capital-intensive businesses.

### 12. Price-to-Book (P/B)
- **Formula:** `Market Cap / Common Shareholders' Equity` (or `Share Price / Book Value per Share`).
- **GAAP / IFRS & XBRL Tags:** `us-gaap:StockholdersEquity` (less preferred equity); `ifrs-full:EquityAttributableToOwnersOfParent`.
- **Interpretation:** Multiple of accounting net worth. Economically linked to ROE via `P/B ≈ (ROE − g) / (k_e − g)`.
- **Pitfalls:** Meaningless or negative for asset-light compounders that repurchase shares above book value (shrinking or turning book equity negative); distorted by goodwill from past M&A.
- **Sector Caveats:** Core metric for **insurers** and asset-backed balance sheets; largely irrelevant for SaaS/capital-light franchises.

### 13. Price-to-Tangible Book Value (P/TBV)
- **Formula:** `Market Cap / (Common Shareholders' Equity − Goodwill − Other Intangible Assets)`.
- **GAAP / IFRS & XBRL Tags:** `us-gaap:StockholdersEquity` − `us-gaap:PreferredStockValue` − `us-gaap:Goodwill` − `us-gaap:IntangibleAssetsNetExcludingGoodwill`.
- **Interpretation:** Multiple of hard, liquidation-accessible equity backing the business.
- **Pitfalls:** Can be negative for acquisitive companies even when highly profitable; ignores off-balance-sheet mark-to-market losses in Held-to-Maturity (HTM) bond portfolios (crucial for banks!).
- **Sector Caveats:** **Primary valuation multiple for banks** (paired with ROTE). Always inspect AOCI and HTM unrealized losses alongside TBV.

### 14. Price-to-Sales (P/S)
- **Formula:** `Market Cap / Revenue`.
- **GAAP / IFRS & XBRL Tags:** Market Cap / `us-gaap:Revenues`.
- **Interpretation:** Equity value per dollar of revenue.
- **Pitfalls:** **Structural basis mismatch**—Market Cap is equity-only while Revenue belongs to all capital providers. A heavily levered company looks artificially cheap on P/S. **Always prefer EV/Sales over P/S** unless comparing zero-debt peers.
- **Sector Caveats:** Legacy screening metric; replace with EV/Sales for non-financials.
