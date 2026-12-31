# Equity Factors & Quantitative Market Math

## Equity Style & Macro Factors
- **Value:** Cheapness relative to fundamentals (Book/Price, Earnings/Price, FCF/EV). Long-run premium compensates for distress/cyclical risk and behavioral overreaction; watch for structural value traps.
- **Momentum:** Persistence of medium-term relative returns (typically trailing 12-month return excluding the most recent 1 month to avoid short-term reversal). Vulnerable to violent "momentum crashes" at market inflection points.
- **Quality:** High and stable profitability (ROIC, ROE, Gross Profitability/Assets), low leverage, strong cash conversion, and low earnings volatility. Historically cushions drawdowns.
- **Growth:** Historical and expected expansion in revenue, earnings, and reinvestment. High growth without high ROIC destroys value; growth factor returns are highly rate-sensitive (long duration).
- **Size (Small Cap):** Historical excess return of smaller-cap stocks over mega-caps, heavily concentrated in illiquidity and quality-filtered small caps ("size × quality").
- **Low Volatility / Low Beta:** Tendency for lower-volatility stocks to earn higher risk-adjusted returns than CAPM predicts (driven by leverage constraints and lottery-ticket preference).
- **Shareholder Payout (Dividend Yield & Buybacks):** Captures capital-return discipline; best combined into Net Shareholder Yield.
- **Macro Exposures (Rates, Credit Spreads, Oil, Gold, USD, Breadth):** Measures a stock's empirical sensitivity to 10Y Treasury yields, high-yield credit spreads, commodities, FX, and market breadth. Distinguish *fundamental cash-flow sensitivity* from *temporary price correlation*.

## Essential Market Math
- **Expected Value (EV):** Probability-weighted average outcome: `E[X] = Σ p_i × x_i`. Crucial for asymmetric bets—a 30% chance of +150% and 70% chance of −20% has positive EV (+31%) even though the modal outcome is a loss.
- **Variance & Standard Deviation (`σ`):** Dispersion around the mean. Financial returns are **fat-tailed (leptokurtic) and skewed**, not Gaussian—normal-distribution `3σ` events happen far more often in markets than textbook bell curves predict.
- **Correlation (`ρ`) & Covariance:** Linear co-movement between two return series (`−1` to `+1`). Correlations are **unstable**—they spike toward `+1` during liquidity crises just when diversification is needed most.
- **Bayes' Theorem:** Disciplined updating of prior probabilities with new evidence: `P(H|E) = [P(E|H) × P(H)] / P(E)`. Anchor on **base rates (priors)** before reacting to a vivid single quarter.
- **Linear & Logistic Regression:** Modeling continuous relationships (e.g., factor betas, P/B vs. ROE) or binary probabilities (e.g., distress). Watch for multicollinearity, omitted variables, and spurious non-stationary regressions.
- **Principal Component Analysis (PCA):** Extracts orthogonal latent drivers of variance from correlated asset returns (e.g., level, slope, and curvature of the yield curve).
- **Stationarity, Autocorrelation & Cointegration:** Price levels are generally non-stationary (random walks), while **returns** are approximately stationary. Cointegrated series share a long-run equilibrium spread even when individual levels wander.
- **Value at Risk (VaR) vs. Expected Shortfall (CVaR):** VaR is the loss threshold at a given confidence level (e.g., 95% 1-day VaR), but says nothing about how bad the tail gets beyond the threshold. **Expected Shortfall (CVaR)** measures the *average loss inside the tail*—far superior for tail-risk management.
- **Monte Carlo Simulation:** Running thousands of stochastic paths across correlated input distributions to inspect full outcome ranges and ruin probabilities rather than false point estimates.
