# Leverage, Liquidity & Working-Capital Efficiency (12 Canonical Ratios)

Always inspect debt footnotes (maturity wall, floating vs. fixed mix, covenants) alongside headline ratios.

---

### 38. Total Debt & Net Debt
- **Formula:** `Total Debt = Short-Term Debt / Current Portion of LT Debt + Long-Term Debt + Finance Lease Liabilities`; `Net Debt = Total Debt − Unrestricted Cash & Equivalents − Short-Term Marketable Investments`. (Negative Net Debt = **Net Cash**. Net Debt is non-GAAP—label it.)
- **GAAP / IFRS & XBRL Tags:** `us-gaap:ShortTermBorrowings`, `us-gaap:LongTermDebtCurrent`, `us-gaap:LongTermDebtNoncurrent`, `us-gaap:FinanceLeaseLiability`, `us-gaap:CashAndCashEquivalentsAtCarryingValue`, `us-gaap:ShortTermInvestments`.
- **Interpretation:** Net financial obligation after freely deployable cash.
- **Pitfalls:** Subtracting **restricted cash**; ignoring operating lease liabilities when comparing against IFRS 16 peers; relying on unamortized carrying value instead of principal face value (check the debt footnote when bonds trade far below par or have large unamortized debt-issuance costs).
- **Sector Caveats:** Not meaningful for banks/insurers. For multi-national issuers, check whether cash is trapped in foreign subsidiaries subject to withholding taxes or currency controls.

### 39. Net Debt / EBITDA
- **Formula:** `Net Debt / LTM EBITDA` (or `Gross Debt / LTM EBITDA` when cash is needed for operations).
- **GAAP / IFRS & XBRL Tags:** Canonical Net Debt / (`us-gaap:OperatingIncomeLoss` + `us-gaap:DepreciationDepletionAndAmortization`).
- **Interpretation:** Years of pre-tax operating cash flow required to pay off net debt. Typically <2.0x is conservative, 2.0–3.5x moderate, >4.0x elevated (industry-dependent).
- **Pitfalls:** Denominator collapses in downturns—a 2.5x cyclical at peak EBITDA can spike to 7x in a recession. Always check **bank covenant definitions** (which often use Adjusted EBITDA and gross debt).
- **Sector Caveats:** Utilities, telecoms, and infrastructure safely carry 3.5–5.5x; cyclical industrials/semis should stay <1.5–2.0x. For REITs, use `Net Debt / EBITDAre`.

### 40. Debt-to-Equity (D/E) & Debt-to-Capital
- **Formula:** `Debt-to-Equity = Total Debt / Total Shareholders' Equity`; `Debt-to-Capital = Total Debt / (Total Debt + Total Equity)`.
- **GAAP / IFRS & XBRL Tags:** Total Debt / `us-gaap:StockholdersEquity`.
- **Interpretation:** Accounting balance-sheet leverage mix.
- **Pitfalls:** Book equity can be artificially tiny or negative due to share buybacks above book value (e.g., McDonald's, Moody's, Domino's), making D/E look scary or `n/m` even when credit quality is investment-grade. Always cross-check against `Net Debt / EBITDA` and **market-value leverage** `Debt / (Debt + Market Cap)`.
- **Sector Caveats:** Primary regulatory/solvency ratio for **BDCs** (statutory asset-coverage cap limits D/E to ~1.0–2.0x) and specialty finance.

### 41. Interest Coverage Ratio (EBIT / Interest)
- **Formula:** `GAAP Operating Income (EBIT) / Gross Interest Expense` (also check `(EBITDA − CapEx) / Cash Interest Paid` for capex-heavy or PIK-debt issuers).
- **GAAP / IFRS & XBRL Tags:** `us-gaap:OperatingIncomeLoss` / `us-gaap:InterestExpense` (or `us-gaap:InterestExpenseDebt`).
- **Interpretation:** Margin of safety for servicing debt interest out of operating profit. >5–8x is generally comfortable; <2.5x signals stress.
- **Pitfalls:** Using net interest expense masks gross debt burden if cash earns high short-term interest that could disappear; ignores **capitalized interest** (which bypasses the income statement) and **PIK (payment-in-kind)** interest; misses refinancing cliffs when low-coupon 2021 debt rolls at higher rates.
- **Sector Caveats:** Not applicable to banks (interest is core revenue/COGS).

### 42. Fixed-Charge Coverage Ratio
- **Formula:** `(EBIT + Operating Lease Rent Expense) / (Gross Interest Expense + Operating Lease Rent Expense + Scheduled Principal Payments)` (standard credit-analyst form; state exact included charges).
- **GAAP / IFRS & XBRL Tags:** `us-gaap:OperatingIncomeLoss`, `us-gaap:OperatingLeaseCost`, `us-gaap:InterestExpense`.
- **Interpretation:** Captures total mandatory fixed financial obligations, including long-term store/aircraft/equipment leases that behave like debt.
- **Pitfalls:** Omitting non-cancellable purchase commitments or minimum royalty guarantees buried in the Commitments & Contingencies footnote.
- **Sector Caveats:** Essential for **retailers, restaurants, airlines, and logistics operators** where lease rent dwarfs balance-sheet debt interest.

### 43. Current Ratio
- **Formula:** `Total Current Assets / Total Current Liabilities`.
- **GAAP / IFRS & XBRL Tags:** `us-gaap:AssetsCurrent` / `us-gaap:LiabilitiesCurrent`; IFRS: `ifrs-full:CurrentAssets` / `ifrs-full:CurrentLiabilities`.
- **Interpretation:** Short-term liquidity cushion over the next 12 months.
- **Pitfalls:** A Current Ratio <1.0x is **not automatically a red flag**—subscription software, grocers, and marketplaces with high deferred revenue or fast inventory turns routinely operate with <1.0x because deferred revenue is a non-cash liability! Conversely, a high ratio stuffed with stale inventory or uncollectible receivables gives false comfort.
- **Sector Caveats:** Not applicable to unclassified balance sheets (banks, insurers, most REITs).

### 44. Quick Ratio (Acid-Test Ratio)
- **Formula:** `(Cash & Equivalents + Short-Term Marketable Securities + Accounts Receivable) / Total Current Liabilities`.
- **GAAP / IFRS & XBRL Tags:** (`us-gaap:CashAndCashEquivalentsAtCarryingValue` + `us-gaap:ShortTermInvestments` + `us-gaap:AccountsReceivableNetCurrent`) / `us-gaap:LiabilitiesCurrent`.
- **Interpretation:** Immediate liquidity excluding slower-moving inventory and prepaid expenses.
- **Pitfalls:** Still distorted by deferred revenue in Current Liabilities and by slow-paying or factored receivables.
- **Sector Caveats:** Useful for distributors, manufacturers, and cyclical retailers; irrelevant for banks/insurers.

### 45. Net Working Capital (NWC) & Operating NWC
- **Formula (Operating NWC — preferred for valuation):** `(Current Operating Assets ex-Cash) − (Current Operating Liabilities ex-Short-Term Debt)` ≈ `Accounts Receivable + Inventory + Other Operating Current Assets − Accounts Payable − Accrued Operating Liabilities − Deferred Revenue`.
- **GAAP / IFRS & XBRL Tags:** `us-gaap:AccountsReceivableNetCurrent`, `us-gaap:InventoryNet`, `us-gaap:AccountsPayableCurrent`, `us-gaap:AccruedLiabilitiesCurrent`, `us-gaap:ContractWithCustomerLiabilityCurrent`.
- **Interpretation:** Operating cash tied up in day-to-day business cycles. **Negative operating NWC** (customers pay upfront before suppliers are paid, as in SaaS or Costco) is a powerful self-funding growth engine.
- **Pitfalls:** Including cash or short-term debt mixes financing with operations; seasonal retailers have artificially low NWC at fiscal year-end (Jan 31)—check quarterly peaks!
- **Sector Caveats:** Critical driver of FCFF (`ΔNWC` is a cash outflow when positive).

### 46. Asset Turnover
- **Formula:** `Revenue / Average Total Assets`.
- **GAAP / IFRS & XBRL Tags:** `us-gaap:Revenues` / avg(`us-gaap:Assets`).
- **Interpretation:** Revenue generated per dollar of asset base (the efficiency leg of DuPont ROE).
- **Pitfalls:** Excess cash and acquisition goodwill inflate Total Assets and depress Asset Turnover without reflecting operational decay—compute **Operating Asset Turnover** (`Revenue / Avg Operating Assets`) to isolate operations.
- **Sector Caveats:** High in grocery/retail/distribution (2–4x+); low in utilities, railroads, and capital-intensive manufacturing (0.2–0.7x).

### 47. Inventory Turnover & Days Inventory Outstanding (DIO)
- **Formula:** `Inventory Turnover = Cost of Revenue (COGS) / Average Inventory`; `DIO = 365 / Inventory Turnover = (Average Inventory / COGS) × 365`.
- **GAAP / IFRS & XBRL Tags:** `us-gaap:CostOfGoodsAndServicesSold` / avg(`us-gaap:InventoryNet`).
- **Interpretation:** Speed at which stock sells through. Rising DIO relative to sales growth is an early warning of demand slowdown, obsolescence, or future markdowns.
- **Pitfalls:** **LIFO vs. FIFO** accounting (US GAAP permits LIFO; IFRS prohibits it)—adjust LIFO companies using the LIFO reserve footnote before comparing to FIFO peers.
- **Sector Caveats:** Key forensic metric for retailers, apparel, semiconductors, and industrial manufacturers; `n/a` for pure software/services.

### 48. Receivables Turnover & Days Sales Outstanding (DSO)
- **Formula:** `Receivables Turnover = Revenue / Average Accounts Receivable`; `DSO = (Average Accounts Receivable / Revenue) × 365`.
- **GAAP / IFRS & XBRL Tags:** `us-gaap:Revenues` / avg(`us-gaap:AccountsReceivableNetCurrent`).
- **Interpretation:** Average days required to collect cash from customers.
- **Pitfalls:** **Sudden DSO spikes** are a classic forensic red flag for channel stuffing, extended payment terms, or aggressive pull-forward revenue recognition. Conversely, sudden DSO drops may reflect **receivables factoring/securitization** (check the cash flow and receivables footnotes).
- **Sector Caveats:** Track YoY on the same quarter to strip seasonality.

### 49. Days Payable Outstanding (DPO) & Cash Conversion Cycle (CCC)
- **Formula:** `DPO = (Average Accounts Payable / COGS) × 365`; `CCC = DIO + DSO − DPO`.
- **GAAP / IFRS & XBRL Tags:** `us-gaap:AccountsPayableCurrent`, `us-gaap:CostOfGoodsAndServicesSold`, `us-gaap:InventoryNet`, `us-gaap:AccountsReceivableNetCurrent`.
- **Interpretation:** Number of days cash is locked in the operating cycle from paying suppliers to collecting from customers. Lower (or **negative**) CCC means suppliers/customers finance the company's growth.
- **Pitfalls:** Artificially stretching DPO via **supply-chain financing (reverse factoring)** temporarily boosts CFO while creating hidden short-term debt-like risk (check ASC 405-50 supplier finance program disclosures!).
- **Sector Caveats:** Crucial for retail, e-commerce, distribution, and manufacturing; not applicable to financials.
