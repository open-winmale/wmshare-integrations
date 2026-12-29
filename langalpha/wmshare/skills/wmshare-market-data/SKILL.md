---
name: wmshare-market-data
description: Use wmshare (赢麻了) for China A-share, Hong Kong and US equity/ETF research — quotes, K-lines, financial statements, announcements, precomputed valuation/quality indicators, dividends, ownership and screening. Trigger when the user asks about A-share/HK/US companies, financial reports, valuation percentiles, dividend yields, announcements or cross-market comparisons.
---

# wmshare Market Data (A-share / HK / US)

wmshare is a governed market-data service for China A-shares, Hong Kong and US
equities and ETFs. All metrics are standardized (rates as decimals, amounts in
CNY/HKD/USD, volumes in shares) and precomputed server-side.

## When to use it

- A-share / Hong Kong / US stock or ETF research, valuation, dividends,
  financial statements, announcements, ownership or screening.
- Do **not** use it for crypto, FX, European/Korea/Taiwan/India equities,
  L2 order books or high-frequency data.

## Workflow

1. Resolve a name or ticker with `wmshare_symbols` (or `wmshare_search`).
2. Check contracts before calling unfamiliar tools: `wmshare_search` then
   `wmshare_contract`.
3. Fetch only what the task needs:
   - One symbol, several metrics: `wmshare_metrics` (cheap, precomputed).
   - Quotes / K-lines: `wmshare_quote`, `wmshare_history`.
   - Financial statements: `wmshare_statement`.
   - Announcements / dividends: `wmshare_disclosures`, `wmshare_dividend`.
   - Screening or peers: `wmshare_screen` (then deep-dive individual symbols).
   - Company research bundle: `wmshare_company`.
   - Remaining APIs: `wmshare_call`; multi-symbol directory functions:
     `wmshare_batch`.
4. Always cite the returned `as_of`/period and note missing values instead of
   filling them with guesses.

## Cost discipline

wmshare bills in EC by materialized rows/tickets. Prefer precomputed
`wmshare_metrics` and single-symbol deep dives over repeated whole-market
history pulls. Use batch calls for multi-symbol directory functions and avoid
looping single-symbol calls.

## Boundaries

Data is for investment research reference only, not investment advice.
wmshare does not promise an institutional SLA. If credentials, quotas or
coverage are unclear, call `wmshare_status`.
