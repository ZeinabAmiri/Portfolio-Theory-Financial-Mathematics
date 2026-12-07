# Data provenance

The two committed CSVs are **synthetic demonstration data**, not LSEG market prices. Their only purpose is runnable unit/integration examples without publishing provider-licensed securities data. The original university assignment used six LSEG/Refinitiv instruments over 2021–2025. Actual exported close-price files were not included with the supplied scripts and slides; they are therefore not reproduced here.

Required schema: `Date` (ISO date or parseable), `Ticker` (string), and `Close` (finite positive number). Input rows are sorted and checked for duplicate `(Ticker, Date)` keys.

For authorized source data use the ignored `data/private/` folder. Separate monthly and daily series are important: Task 4 and Task 5 need daily prices.
