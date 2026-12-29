#!/usr/bin/env python3
"""Companion data tool for ai-berkshire (not an upstream dependency).

Users who choose to use wmshare can copy this file next to `tools/ashare_data.py`
and call it from their fork / agent. Uses wmshare's public SDK; anonymous works
for light testing, or set WMSHARE_CLIENT_ID / WMSHARE_CLIENT_SECRET.

Usage:
    python tools/wmshare_data.py quote 600519
    python tools/wmshare_data.py financials 600519 [years] [income|balance|cashflow]
    python tools/wmshare_data.py indicators 600519 '$ROE_TTM_LAST' '$PCT_PE_TTM_10Y_LAST'
    python tools/wmshare_data.py valuation 600519
    python tools/wmshare_data.py announcements 600519 [limit]
    python tools/wmshare_data.py screen '$ROE_TTM_LAST > 0.15 && !$IS_ST' [limit]
    python tools/wmshare_data.py search 茅台
"""
from __future__ import annotations

import json
import sys
from datetime import date, timedelta
from typing import Any


def _emit(obj: Any) -> None:
    print(json.dumps(obj, ensure_ascii=False, default=str))


def _records(value: Any) -> list[dict]:
    if value is None:
        return []
    if isinstance(value, list):
        return [r if isinstance(r, dict) else {"value": r} for r in value]
    if isinstance(value, dict):
        return [value]
    if hasattr(value, "to_dict"):
        return value.to_dict("records")
    return [{"value": value}]


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        _emit({"error": __doc__})
        return 2
    try:
        import wmshare  # type: ignore
    except ImportError:
        _emit({"error": "wmshare not installed; run: pip install wmshare"})
        return 1

    cmd = argv[1].strip().lower()
    args = argv[2:]
    try:
        cli = wmshare.Client.from_env()
        if cmd == "quote":
            _emit({"ok": True, "data": _records(cli.kline.snapshot(args[0]))})
        elif cmd == "financials":
            sym = args[0]
            years = int(args[1]) if len(args) > 1 else 3
            stmt = (args[2].lower() if len(args) > 2 else "income")
            fn = {"income": cli.statements.income, "balance": cli.statements.balance, "cashflow": cli.statements.cashflow}[stmt]
            _emit({"ok": True, "data": _records(fn(sym, years=years))})
        elif cmd == "indicators":
            sym, codes = args[0], args[1:]
            rows = [{"symbol": sym, "code": c, "value": cli.indicator.get(sym, c)} for c in codes]
            _emit({"ok": True, "data": rows})
        elif cmd == "valuation":
            sym = args[0]
            end = date.today()
            begin = (end - timedelta(days=365 * 2)).isoformat()
            res = cli.valuation.daily_basic(sym, begin=begin, end=end.isoformat())
            data = res.get("data") if isinstance(res, dict) else res
            _emit({"ok": True, "as_of": res.get("as_of") if isinstance(res, dict) else None, "data": _records(data)})
        elif cmd == "announcements":
            sym = args[0]
            limit = int(args[1]) if len(args) > 1 else 20
            end = date.today()
            begin = (end - timedelta(days=365)).isoformat()
            _emit({"ok": True, "data": _records(cli.notice.find(sym, begin, end.isoformat(), limit=limit))})
        elif cmd == "screen":
            where = args[0]
            limit = int(args[1]) if len(args) > 1 else 20
            res = cli.screener.query(where, limit=limit)
            data = res.get("data") if isinstance(res, dict) else res
            rows = _records(data.get("rows") if isinstance(data, dict) else data)
            _emit({"ok": True, "total": int(data.get("count", len(rows))) if isinstance(data, dict) else len(rows), "data": rows})
        elif cmd == "search":
            q = args[0]
            hits = cli.symbols.search(q) if hasattr(cli, "symbols") and hasattr(cli.symbols, "search") else None
            _emit({"ok": True, "data": hits if hits is not None else "symbols.search unavailable; use wmshare_search or stocks list"})
        else:
            _emit({"error": f"unknown command: {cmd}"})
            return 2
    except Exception as exc:  # noqa: BLE001
        _emit({"error": f"{type(exc).__name__}: {exc}"})
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
