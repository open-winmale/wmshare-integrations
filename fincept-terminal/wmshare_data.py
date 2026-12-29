"""
wmshare Data Connector (赢麻了)
Governed A-share / Hong Kong / US equity and ETF data via the official wmshare Python SDK.
Free anonymous access works without credentials; set WMSHARE_CLIENT_ID and WMSHARE_CLIENT_SECRET
(Open Platform app credentials) for higher quota. Returns one JSON line for Qt/C++ integration.

Usage:
  python wmshare_data.py status
  python wmshare_data.py quote <symbol>
  python wmshare_data.py kline <symbol> [limit] [adjust]
  python wmshare_data.py financials <symbol> [years] [statement]
  python wmshare_data.py indicators <symbol> <code> [code ...]
  python wmshare_data.py announcements <symbol> [limit]
  python wmshare_data.py screen <where> [limit]
Output: one JSON line {"success", "data", "count", "source"} or {"success": false, "error"}.
"""

from __future__ import annotations

import os
import sys
from datetime import date, timedelta
from typing import Any, Dict, List

_SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPTS_DIR not in sys.path:
    sys.path.append(_SCRIPTS_DIR)

import fincept_json  # noqa: E402

try:
    import wmshare  # type: ignore
    _WMSHARE_OK = True
except ImportError:
    wmshare = None  # type: ignore
    _WMSHARE_OK = False

# Optional app credentials (Open Platform AppId + API Key). Anonymous access
# works without them; both are passed explicitly when present so Settings >
# Credentials can inject them and the connector catalogue lists the key.
_CLIENT_ID_ENV = os.environ.get("WMSHARE_CLIENT_ID", "")
_CLIENT_SECRET_ENV = os.environ.get("WMSHARE_CLIENT_SECRET", "")


def _client():
    if not _WMSHARE_OK:
        raise RuntimeError(
            "wmshare is not installed; install it with: pip install wmshare"
        )
    if _CLIENT_ID_ENV and _CLIENT_SECRET_ENV:
        return wmshare.Client(client_id=_CLIENT_ID_ENV, client_secret=_CLIENT_SECRET_ENV)
    return wmshare.Client.from_env()


def _records(value: Any) -> List[Dict[str, Any]]:
    if value is None:
        return []
    if isinstance(value, list):
        return [row if isinstance(row, dict) else {"value": row} for row in value]
    if isinstance(value, dict):
        return [value]
    if hasattr(value, "to_dict"):
        return value.to_dict("records")
    return [{"value": value}]


def _ok(data: List[Dict[str, Any]], **extra: Any) -> Dict[str, Any]:
    result: Dict[str, Any] = {
        "success": True,
        "data": data,
        "count": len(data),
        "source": "wmshare",
    }
    result.update(extra)
    return result


def _error(message: str) -> Dict[str, Any]:
    return {"success": False, "error": message}


def _adjust_tag(value: str) -> str | None:
    raw = (value or "").strip().lower()
    if raw in {"qfq", "hfq"}:
        return raw
    return None


def cmd_status() -> Dict[str, Any]:
    cli = _client()
    return _ok(
        [{
            "sdk_version": getattr(wmshare, "__version__", "unknown"),
            "auth_mode": getattr(cli, "auth_mode", "unknown"),
            "coverage": "A-share / Hong Kong / US equities and ETFs",
        }]
    )


def cmd_quote(symbol: str) -> Dict[str, Any]:
    return _ok(_records(_client().kline.snapshot(symbol)))


def cmd_kline(symbol: str, limit: str = "120", adjust: str = "qfq") -> Dict[str, Any]:
    n = int(limit)
    if n <= 0 or n > 1000:
        return _error("limit must be between 1 and 1000")
    frame = _client().kline.bars(symbol, n=n, adj=_adjust_tag(adjust))
    return _ok(_records(frame))


def cmd_financials(symbol: str, years: str = "3", statement: str = "income") -> Dict[str, Any]:
    y = int(years)
    if y <= 0 or y > 10:
        return _error("years must be between 1 and 10")
    kind = (statement or "income").strip().lower()
    stmts = _client().statements
    if kind == "income":
        frame = stmts.income(symbol, years=y)
    elif kind == "balance":
        frame = stmts.balance(symbol, years=y)
    elif kind == "cashflow":
        frame = stmts.cashflow(symbol, years=y)
    else:
        return _error("statement must be one of: income, balance, cashflow")
    return _ok(_records(frame))


def cmd_indicators(symbol: str, *codes: str) -> Dict[str, Any]:
    if not codes:
        return _error("Usage: python wmshare_data.py indicators <symbol> <code> [code ...]")
    cli = _client()
    rows = []
    for code in codes:
        rows.append({"symbol": symbol, "code": code, "value": cli.indicator.get(symbol, code)})
    return _ok(rows)


def cmd_announcements(symbol: str, limit: str = "20") -> Dict[str, Any]:
    n = int(limit)
    if n <= 0 or n > 200:
        return _error("limit must be between 1 and 200")
    end = date.today()
    begin = end - timedelta(days=365)
    frame = _client().notice.find(symbol, begin.isoformat(), end.isoformat(), limit=n)
    return _ok(_records(frame))


def cmd_screen(where: str, limit: str = "20") -> Dict[str, Any]:
    n = int(limit)
    if n <= 0 or n > 200:
        return _error("limit must be between 1 and 200")
    result = _client().screener.query(where, limit=n)
    data = result.get("data") if isinstance(result, dict) else result
    if isinstance(data, dict):
        rows = _records(data.get("rows"))
        return _ok(rows, total=int(data.get("count", len(rows)) or 0))
    return _ok(_records(data))


def _cli_result(args: List[str]) -> Dict[str, Any]:
    command = args[0].strip().lower()
    if command == "status":
        return cmd_status()
    if command == "quote":
        if len(args) < 2:
            return _error("Usage: python wmshare_data.py quote <symbol>")
        return cmd_quote(args[1])
    if command == "kline":
        if len(args) < 2:
            return _error("Usage: python wmshare_data.py kline <symbol> [limit] [adjust]")
        limit = args[2] if len(args) > 2 else "120"
        adjust = args[3] if len(args) > 3 else "qfq"
        return cmd_kline(args[1], limit, adjust)
    if command == "financials":
        if len(args) < 2:
            return _error("Usage: python wmshare_data.py financials <symbol> [years] [statement]")
        years = args[2] if len(args) > 2 else "3"
        statement = args[3] if len(args) > 3 else "income"
        return cmd_financials(args[1], years, statement)
    if command == "indicators":
        if len(args) < 3:
            return _error("Usage: python wmshare_data.py indicators <symbol> <code> [code ...]")
        return cmd_indicators(args[1], *args[2:])
    if command == "announcements":
        if len(args) < 2:
            return _error("Usage: python wmshare_data.py announcements <symbol> [limit]")
        limit = args[2] if len(args) > 2 else "20"
        return cmd_announcements(args[1], limit)
    if command == "screen":
        if len(args) < 2:
            return _error("Usage: python wmshare_data.py screen <where> [limit]")
        limit = args[2] if len(args) > 2 else "20"
        return cmd_screen(args[1], limit)
    return _error(f"Unknown command: {command}")


def main(args=None):
    if args is None:
        args = sys.argv[1:]
    if len(args) < 1:
        return fincept_json.emit(_error("Usage: python wmshare_data.py <command> <args>"))
    try:
        with fincept_json.stdout_to_stderr():
            result = _cli_result(args)
    except Exception as exc:  # noqa: BLE001
        result = _error(f"{type(exc).__name__}: {exc}")
    return fincept_json.emit(result)


if __name__ == "__main__":
    main()
