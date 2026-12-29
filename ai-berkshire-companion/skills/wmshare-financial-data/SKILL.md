---
name: wmshare-financial-data
description: Optional companion data workflow for ai-berkshire users who want to use wmshare (赢麻了) as a structured primary/cross-check source for A-share, Hong Kong and US financial data (statements, valuation metrics, announcements). Not part of the upstream ai-berkshire repo; use voluntarily.
---

# wmshare Financial Data (companion)

This is an optional companion to ai-berkshire's `financial-data` skill. It does
not modify the upstream repo or add a dependency to it. If you choose to use
wmshare, copy `tools/wmshare_data.py` into your fork's `tools/` directory and
run `pip install wmshare` in your environment.

## Usage

- A-share / HK / US quote: `python3 tools/wmshare_data.py quote 600519`
- Statements: `python3 tools/wmshare_data.py financials 600519 5 income`
- Precomputed metrics (PE percentile, ROE, dividend yield): `python3 tools/wmshare_data.py indicators 600519 '$PCT_PE_TTM_10Y_LAST' '$ROE_TTM_LAST' '$BONUS_RATE_3Y_AVG_LAST'`
- Announcements: `python3 tools/wmshare_data.py announcements 600519 10`
- Screening: `python3 tools/wmshare_data.py screen '$ROE_TTM_LAST > 0.15 && !$IS_ST' 20`

## Credentials

- Anonymous `wmshare.Client.from_env()` works for light testing (shared pool,
  rate-limited).
- Set `WMSHARE_CLIENT_ID` and `WMSHARE_CLIENT_SECRET` (from
  https://open.winmale.com) for your own quota.

## Rules

- Keep ai-berkshire's dual-source cross-validation rule: use wmshare as one
  source and the existing public source as the other; mark differences >1%.
- Taiwan stocks are not covered by wmshare — keep FinMind for TW.
- Coverage is A/HK/US equities & ETFs only; no crypto/FX/EU/KR/TW/India, no L2/HFT.
- EC is metered per row/ticket: 120 daily bars ≈ 7,200–9,000 EC; statements 3y
  ≈ 12,653 EC; `indicator.get` ≈ 13 EC. Prefer indicators and small windows.
- Data is for research reference, not investment advice.
