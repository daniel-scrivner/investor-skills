# Investor Skills — Agent Routing Snippet

When working on public-equity research, filings, valuation, or fact-checking, load `investor-research-router` first (or jump straight to a skill below). Never invent numbers from memory when a filing script can fetch primary SEC EDGAR data.

- **investor-research-router** (router): Routes any investing question to the right skill or ordered skill chain.
- **company-first-look** (workflow): Builds a 5-year GAAP XBRL company brief and qualitative primer from SEC filings.
- **investigate-filing-footnotes** (workflow): Extracts 10-K footnotes and diffs Item 1A Risk Factors year-over-year.
- **track-insiders-and-ownership** (data): Parses raw SEC Form 4 XML insider trades and lists Schedule 13D/13G holders.
- **read-a-13f** (data): Reads a fund's 13F filing and what changed, in shares.
- **financial-ratios** (reference): 68 canonical public-equity ratios with XBRL tags and sector rules.
- **valuation-methods** (reference): DCF, WACC, reverse DCF, owner earnings, NAV/SOTP, and multiples with price-blind assessment.
- **accounting-red-flags** (reference): Forensic accounting checklist, accruals, Beneish M-Score, Piotroski F-Score, Altman Z-Score.
- **write-like-bloomberg** (style): Drafts and edits investment memos, briefs, and tables in Bloomberg-grade house style.
- **check-the-work** (gate): Checks a draft against primary filings, PDFs, and 20-Fs with a figure ledger and 1%/5% tolerances.
- **review-investment-draft** (gate): Editor-in-Chief publication gate scoring memos 0–10 with APPROVE or REVISE.
- **danielscrivner** (reference): Searches, reads and quotes danielscrivner.com, with links.

Always lead with GAAP/IFRS, cite filing dates and accession URLs, label claims (`[reported]`, `[calculated]`, `[inferred]`, `[forecast]`, `[opinion]`), include a "What we could not verify" box, and never give buy/sell advice.
