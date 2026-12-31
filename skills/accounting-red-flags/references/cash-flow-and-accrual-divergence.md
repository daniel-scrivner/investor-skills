# Cash Flow & Accrual Divergence Forensics

## 1. Operating Cash Flow (CFO) Illusion Tricks
- **Receivables factoring & securitization:** Selling accounts receivable to a bank pulls future cash collections into *this* quarter's CFO, creating a one-time surge that cannot repeat unless factoring keeps growing. *Diagnostic:* Search the 10-K/10-Q for `factoring`, `securitization`, `sold without recourse`, or `beneficial interest` in the Cash Flow and Receivables footnotes.
- **Supply-chain financing (reverse factoring):** Using a third-party bank program to stretch Accounts Payable from 45 days to 120+ days pumps CFO while creating fragile short-term credit exposure (if the bank pulls the line, cash outflows spike immediately). *Diagnostic:* Inspect the mandatory **ASC 405-50 Supplier Finance Program** footnote for confirmed obligations outstanding.
- **Reclassifying operating outflows as investing outflows:** Capitalizing routine costs (software, content, subscriber acquisition, maintenance) moves cash outflows from **CFO** to **CFI**—inflating CFO (though Free Cash Flow `CFO − CapEx` catches it if you include capitalized software and content in CapEx!).
- **Stock-based compensation (SBC) add-back illusion:** Because SBC is a non-cash expense, GAAP adds it back to Net Income inside CFO. A tech firm losing $100M on GAAP with $250M of SBC reports positive $150M CFO—even though shareholders suffered real economic dilution. **Always evaluate `CFO − SBC` and `FCF − SBC`.**
- **US GAAP vs. IFRS cash-flow classification differences:** Under US GAAP, interest paid and received are strictly in CFO; under IFRS, interest paid and dividends paid may be placed in CFF. Always normalize before comparing a U.S. company against a European/Asian peer.

## 2. Accrual Forensics (Sloan Framework)
- **Operating Accrual Ratio:** `(GAAP Net Income − CFO) / Average Total Assets`.
  - **Healthy:** Near 0% or negative (cash exceeds accounting earnings).
  - **Warning:** Persistently `>+5%` (especially `>+10%`) signals earnings are heavily propped up by non-cash accruals (rising AR, rising inventory, falling payables, or capitalized costs).
- **Cash Conversion Check:** Compute **3-year and 5-year cumulative** `CFO / Net Income` and `(FCF − SBC) / Net Income`. Persistent divergence below `0.80x` in a mature business demands a line-by-line working-capital and capex audit.
