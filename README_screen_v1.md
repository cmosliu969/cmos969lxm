# A-share screening prototype V1

This prototype screens a user-supplied CSV. It does not fetch market data and does not fabricate results. It flags missing fields, selected financial risk signals, peer PE percentile, and trading heat separately.

## Run

Requires Python 3; standard library only.

```powershell
py -3 .\screen_v1.py .\input.csv .\result.csv
```

## Required CSV columns

```text
code,name,industry,as_of_date,report_date,source,audit_opinion,regulatory_flag,revenue_3y_cagr_pct,profit_3y_cagr_pct,ocf_3y_sum,profit_3y_sum,receivables_growth_pct,revenue_growth_pct,inventory_growth_pct,short_debt,cash_unrestricted,interest_expense,ebit,market_cap,pe_ttm,turnover_20d_pct,rel_volume_20d,relative_return_20d_pct
```

Use consistent units (prefer RMB yuan for money), percentages as numeric percentage points (12.5 means 12.5%), and volume ratio as a multiple (1.5 means 1.5x). Record the actual report publication date and market-data as-of date. `source` should identify the source or URL.

## Initial rules

- Three-year cumulative operating cash flow below zero despite positive cumulative profit, or below half of profit: review flag.
- Receivables or inventory growth at least 20 percentage points above revenue growth: review flag.
- Unrestricted cash below half of short-term debt, or EBIT/interest below 1.5: review flag.
- Non-standard audit wording or regulatory flag: priority review.
- Two or more financial flags: multiple-risk review. Missing required fields: data-incomplete.
- Heat indicators are separate from fundamentals. The initial lines (20-day turnover >=10%, relative volume >=1.5x, relative strength +/-10 percentage points) are not industry-calibrated and are not trade signals.

These thresholds are prototype defaults, not validated cutoffs. Do not treat a flag as a finding of fraud or as a buy/sell recommendation. Financial and market data should be verified against issuer filings and exchange disclosures. Full-market automated operation requires a dependable licensed or official data feed and a tested ingestion adapter.
