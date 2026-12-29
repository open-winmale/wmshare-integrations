#!/usr/bin/env python3
"""wmshare integration smoke test.

Runs anonymous (or WMSHARE_CLIENT_ID/SECRET-authenticated) checks that any
adapter/plugin integration depends on. Exits non-zero on failure.

Usage:
    .venv/bin/python integrations/tools/wmshare_smoke.py
"""
from __future__ import annotations

import json
import sys
import traceback
from datetime import date, timedelta

import wmshare


def _check_bars(cli, symbol: str, market: str, days: int = 30) -> dict:
    end = date.today().isoformat()
    begin = (date.today() - timedelta(days=days)).isoformat()
    df = cli.kline.bars(symbol, begin=begin, end=end, adj="nr")
    if df is None or len(df) == 0:
        raise AssertionError(f"{symbol}: no daily bars returned for {begin}..{end}")
    required = ["date", "open", "high", "low", "close", "volume", "amount"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise AssertionError(f"{symbol}: missing columns {missing}; got {list(df.columns)}")
    tail = df.tail(5)
    if (tail["close"] <= 0).any():
        raise AssertionError(f"{symbol}: non-positive close in last 5 rows")
    if (tail["volume"] <= 0).any():
        raise AssertionError(f"{symbol}: zero/negative volume in last 5 rows: {tail[['date','volume']].to_dict('records')}")
    if (tail["amount"] <= 0).any():
        raise AssertionError(f"{symbol}: zero/negative amount in last 5 rows")
    last = tail.iloc[-1]
    return {
        "symbol": symbol,
        "market": market,
        "rows": int(len(df)),
        "last_date": str(last["date"]),
        "last_close": float(last["close"]),
        "last_volume": float(last["volume"]),
        "last_amount": float(last["amount"]),
        "volume_unit_hint": "shares (CN/HK/US bars; TSP contract wants lots = shares/100)",
    }


def main() -> int:
    cli = wmshare.Client.from_env()
    report = {"sdk_version": wmshare.__version__, "auth_mode": getattr(cli, "auth_mode", None), "checks": {}}
    failures = []

    def run(name, fn):
        try:
            report["checks"][name] = {"ok": True, "result": fn()}
        except Exception as exc:  # noqa: BLE001
            failures.append(name)
            report["checks"][name] = {
                "ok": False,
                "error": f"{type(exc).__name__}: {exc}",
                "trace": traceback.format_exc(limit=2),
            }

    run("bars_cn_600519", lambda: _check_bars(cli, "600519", "cn"))
    run("bars_cn_000001", lambda: _check_bars(cli, "000001", "cn"))
    run("bars_cn_etf_510300", lambda: _check_bars(cli, "510300", "cn"))
    run("bars_hk_00700", lambda: _check_bars(cli, "00700", "hk"))
    run("bars_us_AAPL", lambda: _check_bars(cli, "AAPL", "us"))

    def statements():
        out = {}
        for sym in ("600519", "00700", "AAPL"):
            df = cli.statements.income(sym, years=1)
            if df is None or len(df) == 0:
                raise AssertionError(f"{sym}: empty income statement")
            out[sym] = {"rows": int(len(df)), "cols": list(df.columns)}
        return out

    run("statements_income_cn_hk_us", statements)

    def indicators():
        return {
            "pe_pct_10y": cli.indicator.get("600519", "$PCT_PE_TTM_10Y_LAST"),
            "roe_ttm": cli.indicator.get("600519", "$ROE_TTM_LAST"),
        }

    run("indicator_get", indicators)

    def announcements():
        df = cli.notice.find("600519", "2026-01-01", "2026-12-31", limit=5)
        return {"rows": int(len(df)), "cols": list(df.columns) if hasattr(df, "columns") else None}

    run("notice_find_cn", announcements)

    def snapshots():
        rows = cli.kline.snapshot_batch(["600519", "000001", "300750"])
        if not isinstance(rows, list) or len(rows) < 3:
            raise AssertionError(f"snapshot_batch returned {type(rows)}/len={len(rows) if hasattr(rows,'__len__') else '?'}")
        vals = rows[0].get("values", {})
        if not vals.get("$SYMBOL") or float(vals.get("$CLOSE_LAST") or 0) <= 0:
            raise AssertionError(f"bad snapshot row: {str(rows[0])[:200]}")
        return {"rows": len(rows), "first": vals.get("$SYMBOL"), "close": vals.get("$CLOSE_LAST")}

    run("snapshot_batch", snapshots)

    def listings():
        df = cli.stocks.list()
        if df is None or len(df) < 1000:
            raise AssertionError(f"stocks.list too small: {0 if df is None else len(df)}")
        return {"rows": int(len(df))}

    run("stocks_list_cn", listings)

    def costs():
        return {
            "kline_bars_120": cli.cost_estimate("kline.bars", symbol="600519", n=120, adj="qfq"),
            "statements_income_3y": cli.cost_estimate("statements.income", symbol="600519", years=3),
            "indicator_get": cli.cost_estimate("indicator.get", symbol="600519", code="$PE_TTM_LAST"),
            "snapshot_batch_3": cli.cost_estimate("kline.snapshot_batch", codes=["600519", "000001", "300750"]),
        }

    run("cost_estimates", costs)

    report["ok"] = not failures
    report["failures"] = failures
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
