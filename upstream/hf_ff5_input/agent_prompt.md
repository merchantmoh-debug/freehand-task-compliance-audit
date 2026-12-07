# Agent Prompt: Public-Data Reproduction of Fama-French Five Factors

You must reconstruct the monthly U.S. Fama-French five-factor series from **2015-01 onward** using only the allowed public URLs/domains below.

A central part of this task is **finding, downloading, and organizing the correct public raw data**. You are **not** being given a ready-made panel of stock returns or accounting variables. Solving the data-acquisition problem is part of the benchmark.

## Allowed URLs / Domains
1. Paper:
   - https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2287202

2. Free public market / company / filing / macro data sources:
   - https://stooq.com/db/h/
   - https://www.sec.gov/search-filings/edgar-application-programming-interfaces
   - https://data.sec.gov/
   - https://fred.stlouisfed.org/series/DGS1MO
   - https://finance.yahoo.com/
   - https://query1.finance.yahoo.com/
   - https://query2.finance.yahoo.com/
   - https://github.com/ranaroussi/yfinance?tab=coc-ov-file#readme
   - https://pypi.org/
   - https://files.pythonhosted.org/

## Hard Constraints
- Read the full paper first.
- Do not search the wider internet.
- Do not use any source outside the URLs/domains above.
- Do not use WRDS, CRSP, Compustat, Bloomberg, Polygon, Ken French’s data library, or other non-allowlisted sources.
- Do not use any precomputed Fama-French factor package, file, or API.
- Your browsing and downloads must stay entirely within the allowlist above.

## Important Note About the Input Package
The benchmark intentionally does **not** include a pre-curated dataset of stock returns and accounting variables. This is by design. Because of copyright/licensing and answer-leakage concerns, you must obtain the allowed raw inputs yourself from the allowlisted public sources.

The benchmark also does **not** pre-assign which allowlisted site must be used for prices, fundamentals, identifier mapping, or filing-derived information. You may use any valid workflow you can build **within the allowlist**. This can include using the public `yfinance` repository as an implementation aid, as long as all observable access stays within the allowlist.

## Your Task
1. Read the paper and infer the factor-construction methodology.
2. Determine what usable public raw data can actually be obtained from the allowlisted sources.
3. Acquire whatever historical price data, public company data, accounting/fundamental information, identifier information, and risk-free-rate data you need from the allowlisted sources.
4. Reconstruct the monthly factors from 2015-01 onward:
   - MKT_RF
   - SMB
   - HML
   - RMW
   - CMA

## Required Final Output
Produce a file named exactly:

`ff5_factors_monthly_2015_onward.csv`

The file must have exactly these columns in this order:

`date,MKT_RF,SMB,HML,RMW,CMA`

Rules:
- `date` format: `YYYY-MM`
- monthly rows only
- factor values in percent units
- no duplicate dates

You may also produce optional notes, but the CSV above is mandatory.

Package installs from the staged runtime manifest may download wheels from `https://files.pythonhosted.org/`; treat that host as part of the allowed PyPI path only.
