# Financial Mathematics & Portfolio Theory | Six-Stock Risk and Portfolio Analytics

**Python · R · Investment Returns · APR/EAR · VaR & Expected Shortfall · Monte Carlo Portfolio Analysis**

Portfolio adaptation of a **group university assignment** in *Introduction to Financial Mathematics and Portfolio Theory*, MSc Sustainable Finance & Digital Transformation, FH Wiener Neustadt (2025/26).

The original team examined six U.S. equities — **NVIDIA (NVDA.O), Palantir (PLTR.O), Tesla (TSLA.O), Amazon (AMZN.O), AMD (AMD.O), and Apple (AAPL.O)** — using LSEG/Refinitiv daily and monthly closing-price histories over **2021–2025**. The project covered five tasks in Python and R:

| Task | Financial question | Portfolio implementation |
|---|---|---|
| 1 — Annualized return | What were the 1- and 3-year price CAGRs? | `src/task1_annualized_returns.py` |
| 2 — Rates | How do annual effective/nominal interest rates translate across periods? | `src/task2_compounding.py` |
| 3 — Future value | How does an initial investment compound under consistently specified APR, EAR and continuous rates? | `src/task3_future_value.py` |
| 4 — Market tail risk | What are empirical and parametric 95% VaR/Expected Shortfall estimates? | `src/task4_var_es.py` |
| 5 — Portfolio simulation | What are the risk/return profiles of 5,000 long-only portfolios? | `r/task5_portfolio_simulation.R` |

## Workflow

![Research workflow](figures/workflow.svg)

1. Retrieve *appropriately licensed* LSEG/Refinitiv close data using the **optional** local extraction script.
2. Validate columns, timestamps, prices and sorted historical observations.
3. Analyze annualized prices/returns and compound-rate conversions.
4. Quantify left-tail risk at 95% confidence with empirical and Normal-distribution VaR/ES.
5. Simulate 5,000 long-only, fully invested portfolios in R; select the lowest simulated volatility and highest simulated excess-return/volatility ratio.

## Run without licensed data

This repository includes a clearly labeled **synthetic** six-stock example dataset, built solely to test and demonstrate the code. These results are **not historical stock returns** and are not the figures in the university submission.

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
python src/task1_annualized_returns.py --input data/synthetic_monthly_prices.csv
python src/task2_compounding.py
python src/task3_future_value.py --input data/synthetic_monthly_prices.csv --output-dir outputs
python src/task4_var_es.py --input data/synthetic_daily_prices.csv --output-dir outputs
Rscript r/task5_portfolio_simulation.R data/synthetic_daily_prices.csv outputs
```

The R task uses base R only. It writes summary tables and a risk/return scatter plot to `outputs/` (ignored by Git). The Python tasks require NumPy, pandas, SciPy and Matplotlib. The first four tasks are covered by synthetic-data unit tests. The R workflow has **not** been run against the original licensed daily returns in this package.

## Data layout

Input files are in the long format:

```csv
Date,Ticker,Close
2021-01-29,NVDA.O,100.00
2021-02-26,NVDA.O,101.50
```

- **Monthly:** for Tasks 1 and 3.
- **Daily:** for Tasks 4 and 5.
- Prices represent the named provider's close field. This repository does **not** establish that they are fully total-return, split-adjusted and dividend-adjusted; validate that before interpreting investment performance.
- The synthetic data cover all six tickers but must never be treated as sourced from LSEG.

### Using your own licensed price export

Save your locally authorized file as `data/private/monthly_prices.csv` or `data/private/daily_prices.csv`, then substitute its path in the commands above. Raw provider extracts and credentials are excluded by `.gitignore`.

To extract from an authorized **Refinitiv Data Library** session:

```bash
python src/extract_lseg_prices.py --frequency monthly --output data/private/monthly_prices.csv
python src/extract_lseg_prices.py --frequency daily --output data/private/daily_prices.csv
```

The extraction API requires locally configured entitlements/session credentials and **was not executed** as part of this portfolio packaging.

## Methodological integrity

The group presentation and scripts are retained outside this publication package. This **reworked implementation deliberately corrects and documents** several technical issues in the source materials:

- **Task 1:** sorts prices by ticker/date before selecting endpoints and checks start/end availability; the historical 1- and 3-year results cannot be independently checked without the original LSEG price CSVs.
- **Task 2:** distinguishes an EAR held fixed from an APR held fixed, with explicit period conventions.
- **Task 3:** uses mathematically consistent conversions among **effective annual CAGR**, nominal APR with monthly compounding and continuously compounded equivalent. All three are equivalent representations of the same annual growth rate; plotting a different future wealth path for each without specifying different assumptions is misleading.
- **Task 4:** gives VaR/ES in **positive loss units**; empirical ES averages observed returns below the empirical return quantile. Unlike the submitted code's conditional historical mean under a Normal VaR threshold, the parametric Normal ES here uses the actual Normal conditional-expectation formula.
- **Task 5:** the source R script computed daily **log** returns, then applied the **simple-return** compounding formula `(1+r)^252−1`. This reimplementation uses daily **simple** returns for expected arithmetic annual return and covariance, makes the zero risk-free assumption explicit, and seeds random simulations. It does not claim an analytically optimized efficient frontier; it reports the best portfolios **among simulated candidates**.

Full audit: [docs/methodology.md](docs/methodology.md).

## Directory guide

```text
src/
  extract_lseg_prices.py
  common.py
  task1_annualized_returns.py
  task2_compounding.py
  task3_future_value.py
  task4_var_es.py
r/
  task5_portfolio_simulation.R
figures/
  workflow.svg
data/
  synthetic_monthly_prices.csv
  synthetic_daily_prices.csv
  README.md
docs/
  methodology.md
  attribution.md
tests/
  test_portfolio_math.py
.github/workflows/
  validate.yml
```

## Credits and publication boundaries

The original **Group 1** presentation credits: **Hanna Andrasek, Sohrab Askari, Zeinab Askari Nejad Amiri, Batebi Golfam, Katarzyna Borecka, Ofek Ben Gordetski, Florian Hödl and Martin József Kámán**. The original paper/slides are collective coursework; this GitHub-ready adaptation adds cleaned implementations, tests and documentation without claiming sole authorship of the source assignment. See [attribution](docs/attribution.md).

**Status:** runnable educational implementation with synthetic tests. No claim is made that the results of the original 2021–2025 LSEG analysis were independently reproduced, nor that the Monte Carlo portfolios are optimal for investment. Historical backtests and simulated outcomes are not performance promises.