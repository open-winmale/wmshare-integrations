# wmshare plugin for LangAlpha

Agent Plugins 1.0.0 bundle that connects LangAlpha to the official **wmshare
(赢麻了)** remote MCP server (`https://api.winmale.com/v1/mcp`).

## What it adds

- One remote MCP server named `wmshare` with 29 task tools covering A-share,
  Hong Kong and US equities/ETFs: quotes, K-lines, statements, announcements,
  precomputed indicators, screening, dividends, ownership and filings.
- One skill `wmshare-market-data` with workflow and cost guidance.
- One optional secret: `WMSHARE_MCP_TOKEN`.

## Install (LangAlpha desktop / self-hosted)

1. Zip this folder (contents at zip root) or push it to a public Git repo.
2. In LangAlpha open **Plugins → Add → Install plugin** and upload the zip /
   paste the repo URL.
3. When prompted for **wmshare MCP Token**, paste `Bearer <MCP Token>` (generate
   a token at <https://open.winmale.com/mcp>; the `Bearer ` prefix is required).
   You can skip it: anonymous access works for light testing but is shared and
   rate-limited.
4. Ask a question such as: “用 wmshare 对比贵州茅台和五粮液的 ROE、PE 十年分位和 TTM 股息率”.

## Get a token

- Open <https://open.winmale.com/mcp>, log in, generate an MCP Token (shown once).
- The token inherits your wmshare plan quota (free tier available; paid plans
  start at ¥8.88/month).

## Limits and costs

- Coverage: A-share, Hong Kong, US equities and ETFs only.
- No crypto, FX, Europe/Korea/Taiwan/India equities, L2/order book, or
  high-frequency data.
- Metered in EC by rows/tickets. Prefer precomputed metrics and single-symbol
  research over whole-market history pulls.
- Data is for research reference, not investment advice. No institutional SLA.

## Files

- `plugin.json` — Agent Plugins manifest + LangAlpha extension block
- `mcp.json` — remote Streamable HTTP MCP server
- `skills/wmshare-market-data/SKILL.md` — usage skill
