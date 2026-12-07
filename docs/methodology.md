# Methods and audit of source code

## Scope

Original 34-slide group presentation: six securities (NVIDIA, Palantir, Tesla, Amazon, AMD and Apple), 2021–2025 close prices from LSEG; monthly for Tasks 1–3, daily for Tasks 4–5. The supplied ZIP is a set of scripts, **not an input CSV price dataset**. Accordingly, the original computed stock-level price-return and portfolio-weight values have not been independently reproduced here.

## Task 1 — Annualized returns

For prices P0 and P1 with a 1- or 3-year nominal horizon, return is `(P1/P0)^(1/years)-1`. Choose last available observations at or before the horizon cutoff and the end date, require positive prices, and disclose the actual dates used. The original Task 1 did not explicitly sort within each ticker group prior to `.iloc[-1]`, so input order could alter results; this implementation sorts.

## Task 2 — Effective and nominal compounding

For a fixed effective annual rate `EAR`, the period return is `(1+EAR)^T−1`, and the equivalent nominal rate over periods of length `T` is `((1+EAR)^T−1)/T`. Conversely, for a fixed simple nominal annual APR, period return is `APR*T` and the implied EAR is `(1+APR*T)^(1/T)−1`. Continuous annual equivalent of EAR is `ln(1+EAR)`; EAR implied by a continuous annual rate R is `exp(R)−1`. The source uses EAR=APR=0.058 as separate anchor scenarios.

## Task 3 — Consistent annual rate representation

Source Task 3 labels `APR = (End/Start)^(1/years)-1`, which is actually a compounded **effective annual return/CAGR**. It then treats that value as a nominal APR in `(1+APR/12)^12−1` and uses `exp(rate*years)` for both APR and EAR, producing inconsistent compounding conventions. The new implementation sets `EAR=CAGR`, converts to nominal APR12 `12*((1+EAR)^(1/12)-1)`, and to continuously compounded `r_cc=ln(1+EAR)`. When each rate is applied with its matching convention, future wealth is identical by construction. Differences in actual wealth curves would require *different assumed rates or market paths*, not merely equivalent quotation formats.

## Task 4 — Historical and Normal VaR/ES

At 95% confidence, `alpha=0.05`. Let `r` be daily simple returns as decimals, `q_alpha` their empirical alpha quantile, and `mu/sigma` their sample mean/standard deviation.

- Empirical positive-loss VaR: `-q_alpha`; empirical ES: `-mean(r | r <= q_alpha)`.
- Normal parametric positive-loss VaR: `-(mu + sigma*z_alpha)`.
- Normal parametric ES: `-mu + sigma*phi(z_alpha)/alpha`.

Positive-loss values can be negative for continuously profitable samples; do not silently clamp. The academic Task 4's `returns[returns <= VaR_normal].mean()` is **not** the parametric Normal ES—it is a sample tail average conditioned on a Normal threshold. The redesigned script uses the analytical Normal ES. Such unconditional estimates do not establish forecasting validity or out-of-sample risk coverage.

## Task 5 — Portfolio simulation

Original Task 5 uses `tidyquant`, `plotly`, `timetk`, `tidyr` and `forcats`, then simulates 5,000 normalized random `runif()` weight vectors with zero risk-free rate and plots minimum-risk and maximum-Sharpe candidates. The original script uses **log returns**, computes `((mean_log+1)^252)-1`, and combines that with variance-based volatility. This applies a simple-return growth formula to log returns. The new base-R implementation uses **simple daily returns**, daily sample mean, daily sample covariance, arithmetic annualization (`252*mu` and `252*Sigma`), long-only sum-to-one weights drawn via normalized exponentials (`rexp`, Dirichlet(1) distribution), and seeded simulations. This returns a consistent arithmetic expected-return/volatility Sharpe approximation with risk-free rate set to zero.

A Monte Carlo point cloud is **not an exact efficient frontier**, and the lowest-risk/highest-ratio *among 5,000 sampled portfolios* need not be the global optimizer. Differences between this revised method and the submitted original are intentional and should not be attributed to the group's original results.

## Market data and limitations

Close-price adjustment conventions (including splits and dividends) must be verified with the provider. A price return is not automatically a total-return investor experience. Use annualized estimates cautiously for volatile growth stocks; sample windows, missing observations, rebalancing, market frictions, future returns and risk-free assumptions matter.

The LSEG extraction function has been rewritten for defensive validation of the returned wide data. It requires a working entitled Refinitiv session; no connectivity or licensed-price validation was attempted when preparing this portfolio.
