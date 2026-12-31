# Profitability & Returns on Capital (12 Canonical Ratios)

Always compute GAAP/IFRS first; use average balance-sheet denominators for return ratios.

---

### 15. Gross Margin
- **Formula:** `Gross Profit / Revenue = (Revenue − Cost of Revenue) / Revenue`.
- **GAAP / IFRS & XBRL Tags:** `us-gaap:GrossProfit` / `us-gaap:Revenues` (or `us-gaap:CostOfGoodsAndServicesSold`); IFRS: `ifrs-full:GrossProfit` / `ifrs-full:Revenue`.
- **Interpretation:** Unit-level pricing power and direct production economics before overhead, R&D, and distribution.
- **Pitfalls:** Companies classify depreciation, fulfillment, cloud hosting, or customer support inconsistently between COGS and OpEx—always check accounting-policy footnotes before comparing peers.
- **Sector Caveats:** Software/pharma often exceed 70–80%; grocers/distributors run 15–30% yet can earn high ROIC via high asset turnover.

### 16. Operating Margin (EBIT Margin)
- **Formula:** `GAAP Operating Income (EBIT) / Revenue`.
- **GAAP / IFRS & XBRL Tags:** `us-gaap:OperatingIncomeLoss` / `us-gaap:Revenues`; IFRS: `ifrs-full:ProfitLossFromOperatingActivities` / `ifrs-full:Revenue`.
- **Interpretation:** Core operating profitability before financing choices and taxes.
- **Pitfalls:** Non-GAAP operating margins often strip recurring SBC, restructuring, and amortization of acquired intangibles—always show GAAP alongside adjusted.
- **Sector Caveats:** Not standard for banks (use Efficiency Ratio and Pre-Provision Net Revenue margin).

### 17. EBITDA Margin
- **Formula:** `EBITDA / Revenue = (Operating Income + D&A) / Revenue`.
- **GAAP / IFRS & XBRL Tags:** (`us-gaap:OperatingIncomeLoss` + `us-gaap:DepreciationDepletionAndAmortization`) / `us-gaap:Revenues`.
- **Interpretation:** Pre-capex operating cash margin.
- **Pitfalls:** Overstates true economic profitability in capital-intensive businesses where D&A reflects real asset wear; boosted mechanically by capitalizing software/R&D or adopting IFRS 16 lease accounting.
- **Sector Caveats:** Useful in telecom, cable, and software peer comparisons only when paired with CapEx/Sales and SBC/Sales.

### 18. Net Profit Margin
- **Formula:** `Net Income Attributable to Common Shareholders / Revenue`.
- **GAAP / IFRS & XBRL Tags:** `us-gaap:NetIncomeLoss` (less preferred dividends and NCI) / `us-gaap:Revenues`.
- **Interpretation:** Bottom-line share of revenue kept by common shareholders after interest, taxes, and non-operating items.
- **Pitfalls:** Noisy due to tax-rate swings, debt interest, FX gains/losses, and investment mark-to-market noise.
- **Sector Caveats:** Track over multi-year cycles rather than single quarters.

### 19. Operating-to-Gross Margin Ratio (Operating Leverage Efficiency)
- **Formula:** `GAAP Operating Income / GAAP Gross Profit` (same period). `n/a` when gross profit ≤ 0 or not reported.
- **GAAP / IFRS & XBRL Tags:** `us-gaap:OperatingIncomeLoss` / `us-gaap:GrossProfit`.
- **Interpretation:** Measures how much of every gross-profit dollar survives operating overhead (R&D + SG&A) to reach operating profit. High and rising ratios signal disciplined cost structure and true operating leverage; low ratios despite high gross margins signal bloated SG&A or perpetual customer-acquisition spend.
- **Pitfalls:** Can appear temporarily high if a company under-invests in R&D or sales maintenance.
- **Sector Caveats:** Especially revealing for software, consumer brands, and specialty industrials where high gross margins can mask weak bottom-line conversion.

### 20. Return on Equity (ROE)
- **Formula:** `Net Income Attributable to Common / Average Common Shareholders' Equity`, where `Average Equity = (Beginning + Ending) / 2`.
- **GAAP / IFRS & XBRL Tags:** `us-gaap:NetIncomeLossAvailableToCommonStockholdersBasic` / avg(`us-gaap:StockholdersEquity` − preferred).
- **Interpretation:** Rate of return earned on shareholders' accounting capital.
- **Pitfalls:** **Leverage-sensitive**—a mediocre business can manufacture a 30% ROE through heavy debt or buybacks that shrink book equity toward zero. Meaningless (`n/m`) when average equity is negative or near zero.
- **Sector Caveats:** Core profitability metric for **banks and insurers** (where leverage is regulated and intrinsic to the model). Always pair with DuPont decomposition for non-financials.

### 21. DuPont ROE Decomposition
- **Formula (3-step):** `ROE = Net Profit Margin × Asset Turnover × Equity Multiplier = (NI / Rev) × (Rev / Avg Assets) × (Avg Assets / Avg Equity)`.
- **Formula (5-step):** `ROE = Tax Burden (NI/EBT) × Interest Burden (EBT/EBIT) × EBIT Margin (EBIT/Rev) × Asset Turnover (Rev/Avg Assets) × Equity Multiplier (Avg Assets/Avg Equity)`.
- **GAAP / IFRS & XBRL Tags:** Uses Net Income, Pretax Income (`us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest`), EBIT, Revenue, Average Total Assets, Average Common Equity.
- **Interpretation:** Separates **operational quality** (margin × turnover) from **financial leverage** (equity multiplier) and **tax/interest drag**.
- **Pitfalls:** Same negative-equity distortion as headline ROE; check whether rising turnover comes from under-investment or off-balance-sheet leases.
- **Sector Caveats:** Essential diagnostic for distinguishing high-margin/low-turnover luxury brands from low-margin/high-turnover retailers (e.g., Costco) and levered roll-ups.

### 22. Return on Assets (ROA)
- **Formula:** `Net Income / Average Total Assets` (or unlevered variant: `NOPAT / Average Total Assets`).
- **GAAP / IFRS & XBRL Tags:** `us-gaap:NetIncomeLoss` / avg(`us-gaap:Assets`); IFRS: `ifrs-full:ProfitLoss` / avg(`ifrs-full:Assets`).
- **Interpretation:** Profit generated per dollar of total balance-sheet assets, regardless of financing mix.
- **Pitfalls:** Standard `NI / Avg Assets` mixes an equity numerator with a total-asset denominator; cash hoards and acquisition goodwill depress ROA.
- **Sector Caveats:** Key health benchmark for **banks** (~1.0–1.5% is strong for U.S. banks) because assets are directly linked to regulatory capital.

### 23. Return on Invested Capital (ROIC)
- **Formula:** `NOPAT / Average Invested Capital`, where:
  - `NOPAT = GAAP EBIT × (1 − Effective Tax Rate)` (tax rate capped 0–40%; use statutory rate if pretax income ≤ 0 or rate outside 0–40% and label `statutory`).
  - `Invested Capital = Total Equity + Total Debt + Finance Leases − Excess Cash` (INCLUDING goodwill and acquired intangibles; also show **ROIC ex-goodwill** when acquisitions are material).
  - `Average Invested Capital = (Beginning IC + Ending IC) / 2`.
- **GAAP / IFRS & XBRL Tags:** `us-gaap:OperatingIncomeLoss`, `us-gaap:IncomeTaxExpenseBenefit`, `us-gaap:StockholdersEquity`, Debt tags, `us-gaap:CashAndCashEquivalentsAtCarryingValue`, `us-gaap:Goodwill`.
- **Interpretation:** The gold-standard measure of capital-allocation efficiency: after-tax operating return on all capital tied up in the business. Including goodwill tests M&A discipline; excluding goodwill tests underlying unit economics.
- **Pitfalls:** Using ending IC instead of average IC; failing to define "excess cash" (state whether all cash/ST investments are subtracted or an operating-cash floor is kept); operating-lease mismatch under IFRS 16 (include lease liabilities only if EBIT is post-ROU depreciation); negative/near-zero IC (`n/m`, common in negative-working-capital software/franchise models).
- **Sector Caveats:** **Not applicable to banks or insurers.** For negative-working-capital compounders, supplement with Incremental ROIC and Return on Tangible Operating Capital.

### 24. Incremental Return on Invested Capital (ROIIC)
- **Formula:** `ΔNOPAT / ΔInvested Capital` over a 3-to-5-year window: `(NOPAT_t − NOPAT_{t-n}) / (IC_t − IC_{t-n})`.
- **GAAP / IFRS & XBRL Tags:** Multi-year differences of canonical NOPAT and Invested Capital.
- **Interpretation:** Measures the return earned on *new* capital deployed—what actually drives future compounding (`Growth = ROIIC × Reinvestment Rate`).
- **Pitfalls:** Single-year ROIIC is violently noisy due to capex lumpiness, M&A timing, and cyclicality—always measure over **3–5 years** (or cumulative ΔNOPAT / cumulative reinvestment). Meaningless when `ΔIC ≤ 0`.
- **Sector Caveats:** Crucial for serial acquirers and mature franchises where legacy high-ROIC assets mask low-return new investments.

### 25. ROIC − WACC Spread & Economic Profit (EVA)
- **Formula:** `Value Spread = ROIC − WACC` (in percentage points); `Economic Profit (EVA) = (ROIC − WACC) × Average Invested Capital = NOPAT − (WACC × Average Invested Capital)`.
- **GAAP / IFRS & XBRL Tags:** Canonical ROIC and Average IC paired with market-value-weighted WACC.
- **Interpretation:** Growth creates intrinsic value **only when `ROIC > WACC`**. Positive economic profit shows dollar value created above the opportunity cost of all capital.
- **Pitfalls:** False precision in WACC (tiny changes in beta/ERP shift the spread); ignoring goodwill hides value-destructive M&A (always show spread both with and without goodwill when acquisitions are material).
- **Sector Caveats:** Not applicable to banks/insurers (use `ROTE − Cost of Equity` instead).

### 26. Return on Capital Employed (ROCE)
- **Formula:** `EBIT / Average Capital Employed`, where `Capital Employed = Total Assets − Current Liabilities` (equivalently `Total Equity + Non-Current Liabilities`).
- **GAAP / IFRS & XBRL Tags:** `us-gaap:OperatingIncomeLoss` / avg(`us-gaap:Assets` − `us-gaap:LiabilitiesCurrent`).
- **Interpretation:** Pre-tax return on long-term capital employed in the business; widely used in UK/European and industrial analysis.
- **Pitfalls:** Pre-tax numerator cannot be compared directly to after-tax WACC; includes excess cash in Total Assets (which depresses ROCE for cash-rich firms) and excludes short-term debt that sits inside Current Liabilities.
- **Sector Caveats:** Common in European industrial and quality-compounder screens (e.g., Terry Smith style); reconcile with after-tax ROIC before valuation.
