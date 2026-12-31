# wmshare Integrations

Official integration assets for using **wmshare (赢麻了)** — governed A-share, Hong Kong and US equity/ETF data — inside open-source finance applications.

- Website: <https://open.winmale.com>
- Python SDK: `pip install wmshare` (BSD-3-Clause)
- Remote MCP (no install): `https://api.winmale.com/v1/mcp` (Streamable HTTP; optional `Authorization: Bearer <MCP Token>` from <https://open.winmale.com/mcp>)
- Coverage: A-share / Hong Kong / US equities and ETFs only. No crypto, FX, Europe/Korea/Taiwan/India, L2 order books or HFT. HK/US minute history is seal-only. Data is for research reference, not investment advice.

## Contents

| Path | Purpose | Integration status |
|---|---|---|
| `langalpha/wmshare/` + `langalpha/dist/wmshare-langalpha-plugin-1.0.0.zip` | Agent Plugins 1.0.0 bundle for LangAlpha: remote MCP server `wmshare` + `wmshare-market-data` skill + optional `WMSHARE_MCP_TOKEN` secret | Upload zip in LangAlpha → Plugins → Add → Install plugin |
| `uzi-skill/wmshare_provider.py` + `patches/uzi-skill-wmshare-phase1.patch` | Optional `wmshare` K-line provider for [UZI-Skill](https://github.com/wbh604/UZI-Skill) (opt-in via `UZI_PROVIDERS_KLINE=wmshare,akshare`) | PR pending |
| `fincept-terminal/wmshare_data.py` | Standalone CLI connector for [FinceptTerminal](https://github.com/Fincept-Corporation/FinceptTerminal) (`quote/kline/financials/indicators/announcements/screen/status`) | Issue/PR pending scope approval |
| `ai-berkshire-companion/` | Voluntary companion CLI + skill for [ai-berkshire](https://github.com/xbtlin/ai-berkshire) users (not an upstream PR; upstream excludes commercial API/MCP) | Companion only |
| `tools/wmshare_smoke.py` | Anonymous smoke test: CN/HK/US K-lines (OHLCV present), statements, indicators, announcements, snapshot batch, stock list, EC cost estimates | Run before/after adapter changes |

## Smoke test

```bash
python -m pip install wmshare
python tools/wmshare_smoke.py
```

Exit code 0 means all checks passed; output is JSON. Set `WMSHARE_CLIENT_ID` and `WMSHARE_CLIENT_SECRET` for your own quota; without them it uses the shared anonymous pool.

## Cost notes (measured 2026-12-29, wmshare 4.60.1)

| Call | EC (approx.) |
|---|---:|
| `kline.bars(n=120)` | 7,200–9,000 / symbol |
| `kline.last` | 66–152 / symbol |
| `statements.income(years=3)` | 8,857–20,244 / symbol (measured 12,653) |
| `indicator.get` | 9–20 / metric (measured 13) |
| `notice.find` (one quarter) | 247–566 / query |
| `kline.snapshot_batch` (≥3 symbols) | ≈58 / symbol (full market ≈330k / poll) |
| `stocks.list()` | 76–174 |

wmshare is a good fit for per-symbol research, precomputed indicators, announcements and server-side screening; it is **not** a fit for whole-market history sync, full-market real-time polling or high-frequency strategies.

## Tracking

- LangAlpha issue: https://github.com/ginlix-ai/LangAlpha/issues/1213 (plugin zip release: https://github.com/open-winmale/wmshare-integrations/releases/tag/v1.0.0)
- UZI-Skill: adopted via maintainer PR #136 into v3.10.0 (`e4ad340`) — https://github.com/wbh604/UZI-Skill/pull/136 (PR #135 closed as superseded)
- FinceptTerminal: implemented in v4.5.4 (`d9b170055`) — https://github.com/Fincept-Corporation/FinceptTerminal/issues/448
- TradingAgents-CN issue #833: https://github.com/hsliuping/TradingAgents-CN/issues/833
- Vibe-Trading issue #2735: https://github.com/HKUDS/Vibe-Trading/issues/2735
- daily_stock_analysis issue #2963: https://github.com/ZhuLinsen/daily_stock_analysis/issues/2963
- QuantDinger discussion #522: https://github.com/orgs/OpenByteInc/discussions/522

## License

BSD-3-Clause (see `LICENSE`). Individual adapter files are intended to be contributed under each upstream project's license/contribution terms.
