# Relative Valuation (Peer Comps) & Sector Models

## 1. Disciplined Peer Comps Checklist
1. **Pick true economic peers:** Match on business model, end-market cyclicality, growth rate, capital intensity, and geography—not lazy GICS codes.
2. **Standardize every metric:** Align fiscal year-ends (calendarize to LTM/NTM), enforce identical EV definitions (cash, leases, minority interest), and use GAAP first (or identical non-GAAP adjustments across all peers).
3. **Never compare multiples in isolation:** A stock trading at 12x EV/EBIT vs. peers at 18x is *not* cheap if its ROIC is 8% vs. peers at 22% or its growth is 2% vs. 12%.
4. **Anchor every multiple to its economic driver:**
   - `P/E` ↔ Expected EPS growth, ROE, payout ratio, cost of equity.
   - `P/B` ↔ `(ROE − g) / (k_e − g)` (plot **P/B vs. ROE** or **P/TBV vs. ROTE** regression).
   - `EV/IC` ↔ `(ROIC − g) / (WACC − g)` (plot **EV/IC vs. ROIC**).
   - `EV/Sales` ↔ Steady-state **Operating Margin** and growth rate (plot **EV/Sales vs. EBIT Margin**).
   - `EV/EBITDA` ↔ Reinvestment needs, tax rate, and growth.

## 2. Sector-Specific Valuation Playbook

| Sector | Primary Valuation Methods | Metrics to Avoid | Key Value Drivers & Traps |
|---|---|---|---|
| **Banks** | P/TBV vs. ROTE regression; Excess-Return / Dividend Discount Model | EV/EBITDA, EV/Sales, FCF | CET1 buffer, NIM stability, credit-cycle normalized provisions, AOCI/HTM unrealized bond losses, deposit beta. |
| **P&C Insurers** | P/B vs. Normalized ROE; Sum of tangible book + PV of underwriting/float spread | EV/EBITDA, FCF | 5–10 year Combined Ratio, reserve-development triangles, catastrophe exposure, investment-portfolio duration/credit. |
| **REITs** | P/AFFO, Implied Cap Rate (`NOI / EV`), Property-level NAV | P/E, EV/Sales | Same-store NOI growth, occupancy, lease-expiration ladder, Debt/EBITDAre, floating-rate debt refinancing wall. |
| **BDCs** | Price/NAV vs. NII ROE; Dividend Discount Model | EV/EBITDA, GAAP P/E | Cash NII (ex-PIK) dividend coverage, non-accruals at cost & fair value, fee structure, NAV/share erosion history. |
| **Cyclicals (Commodities, Autos, Semis, Shipping)** | Mid-cycle EV/EBIT & FCF; Replacement-Cost EV/Capacity; P/TBV at trough | Peak-cycle P/E or EV/EBITDA | **The Cyclical P/E Trap:** Cyclicals look cheapest at the top of the cycle and most expensive at the bottom. Normalize margins across a full 7–10 year cycle. |
| **Serial Acquirers** | Multi-year Organic + M&A FCFF DCF; EV/EBITA vs. ROIIC; Reinvestment-runway model | Single-year GAAP P/E (distorted by intangible amortization) | Organic growth ex-M&A, acquisition multiples paid, ROIC *including* goodwill, debt capacity, decentralized culture durability. |
| **High-Growth SaaS / Platforms** | Reverse DCF; Steady-State EV/NOPAT (3–5 years out); EV/Gross Profit vs. Rule of 40 (SBC-adjusted) | Unadjusted EV/FCF (ex-SBC), EV/Sales without margin anchor | NRR/GRR, SBC as % of revenue, GAAP operating-margin inflection, CAC payback. |
