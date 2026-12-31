# DCF, WACC & Terminal Value

## 1. Choosing FCFF vs. FCFE
- **Use FCFF (Firm DCF)** as the default for non-financial companies, especially when leverage is changing or debt is material.
- **Use FCFE (Equity DCF)** only when capital structure is stable, or for financial institutions (where debt is raw material—or use Dividend Discount / Excess-Return models for banks).

## 2. Canonical Cash-Flow Formulas
- **FCFF (EBIT path):** `EBIT × (1 − Tax Rate) + D&A − CapEx (incl. Capitalized Software) − ΔOperating NWC − SBC (when SBC > 5% of revenue)`.
- **FCFF (CFO cross-check):** `CFO + Interest Paid × (1 − Tax Rate) − CapEx`. If the two differ by >5%, reconcile the gap explicitly.
- **Tax-rate rule:** Use reported effective tax rate only if pretax income > 0 and rate is 0–40%; otherwise use home statutory rate (U.S. ~21% federal + material state) and label `statutory`.

## 3. Growth-Reinvestment Consistency Check
Every forecast must obey:
`Expected EBIT Growth (g) = Reinvestment Rate × ROIIC`
where `Reinvestment Rate = (CapEx − D&A + ΔOperating NWC) / NOPAT`.
- **Red flag:** Modeling 15% annual EBIT growth with a 10% reinvestment rate implies an extraordinary **150% ROIIC**. Verify whether the moat genuinely supports that (e.g., negative-working-capital software) or if the model is understating required capex/NWC.

## 4. Weighted Average Cost of Capital (WACC)
`WACC = k_e × [E / (E + D)] + k_d × (1 − t) × [D / (E + D)]`
- **Weights (`E` and `D`):** Must be **market values** (Market Cap; Debt at market value or book as a labeled approximation). Book equity weights wildly understate equity's true share.
- **Cost of Equity (`k_e` via CAPM):** `k_e = R_f + β × ERP (+ Country Risk Premium if applicable)`.
  - `R_f`: 10-year sovereign yield in the **same currency** as the cash flows.
  - `β`: Prefer bottom-up unlevered industry beta re-levered to the company's target debt/equity ratio over noisy single-stock regression beta.
  - `ERP`: Implied equity risk premium (historically ~4.5%–5.5% in developed markets; state exact source and date).
- **Cost of Debt (`k_d`):** **Current marginal pre-tax borrowing rate** (yield-to-maturity on existing bonds or synthetic credit-spread rate over `R_f`), *never* the historical coupon on legacy debt.

## 5. Terminal Value (Often 60–80% of Total DCF Value)
Always compute **both** methods and cross-check them against each other:
1. **Perpetuity / Gordon Growth Model (preferred anchor):**
   `TV_N = FCFF_{N+1} / (WACC − g_∞)`
   - **Hard ceiling:** Terminal growth `g_∞` cannot exceed long-run nominal GDP growth (~2–3% in developed markets, or capped at `R_f`).
   - **Reinvestment check in terminal year:** `Terminal Reinvestment Rate = g_∞ / Terminal ROIC`. As competitive advantages fade, `Terminal ROIC` should converge toward `WACC` (or a modest durable spread for wide-moat franchises). Never leave `Terminal Reinvestment = 0` while `g_∞ = 3%`!
2. **Exit Multiple Cross-Check:**
   `TV_N = Metric_N × Exit Multiple` (e.g., `EBITDA_N × Exit EV/EBITDA`).
   - Compute the **implied perpetuity growth rate** of your exit multiple and verify it is economically plausible. Beware circularity (using today's bubble multiple as an exit multiple turns a DCF into disguised comps).

## 6. Bridge from Enterprise Value to Equity Value per Share
`Equity Value = PV(Explicit FCFF) + PV(Terminal Value) + Unrestricted Cash & ST Investments + Non-Operating Assets (if valued separately) − Total Debt (incl. Finance Leases) − Preferred Stock − Minority Interest − Unfunded Pension / Material Contingent Liabilities`
Divide by **fully diluted shares** (including in-the-money options/RSUs/convertibles, or subtract option fair value explicitly).

## 7. Mandatory Sensitivity Table
Never present a single point estimate without a **2D sensitivity grid** (e.g., `WACC` ±100 bps on rows × `Terminal Growth` ±50 bps or `Terminal Margin` on columns) plus Bear / Base / Bull scenarios.
