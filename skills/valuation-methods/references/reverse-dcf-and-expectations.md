# Reverse DCF & Expectations Investing

A traditional DCF asks "What is this stock worth?"—which invites confirmation bias. A **Reverse DCF** asks the sharper question: **"What future operating performance must happen for today's share price to deliver my required return?"**

## 1. Setup & Mechanics
1. **Lock the market price:** Start from today's exact Enterprise Value (for FCFF) or Market Cap (for FCFE) and state the price date.
2. **Fix the hurdle rate:** Set WACC (or your personal required equity hurdle rate, e.g., 10–12%) and terminal assumptions (`g_∞`, terminal reinvestment rate, steady-state tax rate).
3. **Solve for the unknown driver:** Solve numerically for the single operating variable that makes `Model Value = Current Market Price`. Common solved variables:
   - **Implied 5-year Revenue CAGR** (holding operating margin and capital intensity fixed)
   - **Implied Steady-State Operating / FCF Margin** (holding revenue growth fixed)
   - **Implied Competitive Advantage Period (Fade)** (years the company must sustain excess ROIC above WACC before fading)

## 2. Two-Variable Discipline (Avoiding Single-Variable Illusion)
Because the solved variable absorbs every error in the fixed assumptions—and infinite combinations of growth and margin produce the same price—**always show at least two solved variables** (e.g., a small iso-value table showing the pairs of `5Y Revenue CAGR` and `Year-5 Operating Margin` that justify today's price).

## 3. Base-Rate Comparison (The Reality Check)
Compare the market-implied assumptions directly against historical **reference-class base rates** (Mauboussin / Credit Suisse base-rate discipline):
- How often do companies of this revenue scale sustain >15% or >20% organic revenue CAGR for 5 consecutive years? (Rarely—base rates drop sharply as revenue crosses $1B, $10B, $50B.)
- Does the implied steady-state operating margin exceed the best-in-class peer in the industry's history?
- Does the implied reinvestment rate violate `g = Reinvestment × ROIIC`?

## 4. Decision Framing
- **Attractive asymmetric setup:** Market price implies pessimistic assumptions *well below* industry base rates and conservative fundamental reality (e.g., pricing permanent margin collapse or negative growth for a healthy franchise).
- **Priced for perfection:** Market price requires top-decile 5-year growth *and* peak margins simultaneously just to earn WACC—leaving zero margin of safety if execution slips.
