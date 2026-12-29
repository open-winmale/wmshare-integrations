# ai-berkshire companion (optional, not upstream)

`ai-berkshire` explicitly says commercial API/MCP integrations are out of scope
for upstream contributions. This folder is therefore **not** a PR to
`xbtlin/ai-berkshire`; it is a companion users can copy into their own fork if
they choose to use wmshare.

Contents:

- `tools/wmshare_data.py` — standalone CLI (quote/financials/indicators/valuation/announcements/screen/search)
- `skills/wmshare-financial-data/SKILL.md` — workflow/cost notes

Test locally:

```bash
pip install wmshare
python3 tools/wmshare_data.py quote 600519
python3 tools/wmshare_data.py indicators 600519 '$ROE_TTM_LAST'
```
