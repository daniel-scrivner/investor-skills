# Governance, Non-GAAP Abuse & Quantitative Forensic Scores

## 1. Beneish M-Score (8-Variable Earnings Manipulation Model)
Developed by Messod Beneish (1999) to flag probable earnings manipulators from two consecutive years of financial statements:
`M = −4.84 + 0.920(DSRI) + 0.528(GMI) + 0.404(AQI) + 0.892(SGI) + 0.115(DEPI) − 0.172(SGAI) + 4.679(TATA) − 0.327(LVGI)`
- **DSRI** (Days Sales in Receivables Index): `(AR_t / Sales_t) / (AR_{t-1} / Sales_{t-1})` — >1.0 flags revenue inflation/collection slowdown.
- **GMI** (Gross Margin Index): `GM_{t-1} / GM_t` — >1.0 flags deteriorating margins (incentive to manipulate).
- **AQI** (Asset Quality Index): `[1 − (CA_t + PPE_t + Sec_t) / TA_t] / [1 − (CA_{t-1} + PPE_{t-1} + Sec_{t-1}) / TA_{t-1}]` — >1.0 flags rising cost deferral/intangibles.
- **SGI** (Sales Growth Index): `Sales_t / Sales_{t-1}` — high growth creates capital pressure and control strain.
- **DEPI** (Depreciation Index): `[Dep_{t-1} / (Dep_{t-1} + PPE_{t-1})] / [Dep_t / (Dep_t + PPE_t)]` — >1.0 flags slowed depreciation / extended useful lives.
- **SGAI** (SG&A Index): `(SGA_t / Sales_t) / (SGA_{t-1} / Sales_{t-1})` — rising overhead signals declining efficiency.
- **LVGI** (Leverage Index): `[(CL_t + LTD_t) / TA_t] / [(CL_{t-1} + LTD_{t-1}) / TA_{t-1}]` — rising leverage raises covenant pressure.
- **TATA** (Total Accruals to Total Assets): `(Income from Continuing Operations − CFO) / TA_t` — high positive accruals carry the heaviest weight (+4.679).
- **Threshold:** `M > −1.78` flags elevated probability of manipulation (triage signal for deep footnote review, never proof of fraud on its own; not applicable to financials).

## 2. Non-GAAP & Adjusted EBITDA Red Flags
- **Chronic add-backs:** Stripping out SBC, recurring restructuring, legal settlements, store pre-opening costs, or "acquisition integration" every single quarter for years.
- **Definition creep:** Quietly redefining Adjusted EBITDA or Free Cash Flow year-over-year to hide deterioration (compare the Non-GAAP reconciliation table against the prior year's 10-K/8-K).
- **GAAP-to-Non-GAAP divergence:** When GAAP earnings are flat/falling while Non-GAAP EPS marches steadily upward.

## 3. Auditor, Controls & Governance Warning Signs
- **Internal Control over Financial Reporting (ICFR):** Any **Material Weakness** in Item 9A (10-K) or Item 4 (10-Q) signals broken accounting plumbing.
- **Auditor changes & CAMs:** Sudden resignation or dismissal of a Big 4 auditor (Form 8-K Item 4.01) or new Critical Audit Matters (CAMs) focused on revenue recognition, goodwill, or related parties.
- **Executive turnover & incentives (DEF 14A):** Sudden CFO or Chief Accounting Officer departure; executive bonuses tied purely to Revenue or Adjusted EBITDA rather than ROIC, per-share FCF, or GAAP EPS.
- **Related-party transactions:** Leases, loans, vendor contracts, or consulting fees paid to entities owned by founders, directors, or family members (DEF 14A & Related-Party footnote).
- **Dual-class / pledged shares:** Controlling insiders pledging large blocks of stock as collateral for personal margin loans (forced-liquidation risk; disclosed in DEF 14A).
