"""Smart money on Hyperliquid: every account and position on its perps exchange is public.

The leaderboard (stats-data.hyperliquid.xyz/Mainnet/leaderboard, about 40 MB, undocumented, 47,160 rows on
2026-12-05) gives each account's value and its PnL by day, week, month and all time. The traders kept: account value
at least `min_account`, all-time PnL above zero, ranked by this month's PnL. Their open positions come from the info
API (POST api.hyperliquid.xyz/info, type clearinghouseState, weight 2 of the 1,200 a minute each IP gets).
A month's PnL is luck as often as skill, and some leaders are market makers: positioning, not a signal.
"""
from __future__ import annotations

import json
import time
import urllib.request
from pathlib import Path
from typing import Any

import httpx

from edgewise.data.onchain.labels import DIR, EVM_RE

LEADERS_URL = "https://stats-data.hyperliquid.xyz/Mainnet/leaderboard"
INFO = "https://api.hyperliquid.xyz/info"
LEADERS = DIR / "hl-leaders.json"
MAX_BOARD = 128 * 2**20


def _pnl(row: dict[str, Any], window: str) -> float:
    return float(dict(row.get("windowPerformances") or []).get(window, {}).get("pnl") or 0)


def rank(rows: list[dict[str, Any]], top: int, min_account: float) -> list[dict[str, Any]]:
    keep = [r for r in rows if EVM_RE.match(str(r.get("ethAddress") or "")) and float(r.get("accountValue") or 0) >= min_account
            and _pnl(r, "allTime") > 0]
    keep.sort(key=lambda r: -_pnl(r, "month"))
    return [{"addr": r["ethAddress"].lower(), "rank": i + 1, "name": r.get("displayName"), "account": float(r["accountValue"]),
             "month_pnl": _pnl(r, "month"), "all_pnl": _pnl(r, "allTime")} for i, r in enumerate(keep[:top])]


def leaders(top: int, min_account: float, max_age_h: float, path: Path = LEADERS) -> list[dict[str, Any]]:
    """The ranked traders, from a saved copy unless it is older than `max_age_h`. The download is size-capped."""
    if path.is_file() and time.time() - path.stat().st_mtime < max_age_h * 3600:
        saved = json.loads(path.read_text(encoding="utf-8"))
        if saved.get("top") == top and saved.get("min_account") == min_account:
            return saved["traders"]
    buf = bytearray()
    with httpx.stream("GET", LEADERS_URL, headers={"User-Agent": "Edgewise"}, timeout=60, follow_redirects=False) as r:
        r.raise_for_status()
        for chunk in r.iter_bytes():
            buf += chunk
            if len(buf) > MAX_BOARD:
                raise ValueError(f"Hyperliquid leaderboard over {MAX_BOARD} bytes: not read")
    traders = rank(json.loads(buf)["leaderboardRows"], top, min_account)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"top": top, "min_account": min_account, "traders": traders}), encoding="utf-8")
    return traders


def positions(addr: str) -> list[dict[str, Any]]:
    body = json.dumps({"type": "clearinghouseState", "user": addr}).encode()
    req = urllib.request.Request(INFO, data=body, headers={"Content-Type": "application/json", "User-Agent": "Edgewise"})
    with urllib.request.urlopen(req, timeout=15) as r:
        state = json.loads(r.read(4 * 2**20))
    out = []
    for ap in state.get("assetPositions") or []:
        p = ap.get("position") or {}
        size = float(p.get("szi") or 0)
        if size:
            out.append({"coin": str(p.get("coin")), "side": "long" if size > 0 else "short", "usd": float(p.get("positionValue") or 0),
                        "entry": float(p.get("entryPx") or 0), "upnl": float(p.get("unrealizedPnl") or 0),
                        "lev": (p.get("leverage") or {}).get("value"),
                        "liq": float(p["liquidationPx"]) if p.get("liquidationPx") else None})
    return out


def snapshot(traders: list[dict[str, Any]], pause: float = 0.1) -> dict[str, Any]:
    rows = []
    for t in traders:
        try:
            rows.append({**t, "positions": positions(t["addr"])})
        except Exception:  # noqa: BLE001, S112 - one account failing leaves the rest
            continue
        time.sleep(pause)
    return {"at": time.time(), "traders": rows}


def summarize(snap: dict[str, Any], coins: int = 12) -> dict[str, Any]:
    by: dict[str, dict[str, Any]] = {}
    biggest = []
    for t in snap.get("traders", []):
        for p in t["positions"]:
            c = by.setdefault(p["coin"], {"coin": p["coin"], "long_usd": 0.0, "short_usd": 0.0, "n_long": 0, "n_short": 0})
            c[f"{p['side']}_usd"] += p["usd"]
            c[f"n_{p['side']}"] += 1
            biggest.append({**p, "rank": t["rank"], "addr": t["addr"], "name": t["name"]})
    rows = sorted(by.values(), key=lambda c: -(c["long_usd"] + c["short_usd"]))[:coins]
    for c in rows:
        c["net_usd"] = c["long_usd"] - c["short_usd"]
    biggest.sort(key=lambda p: -p["usd"])
    return {"at": snap.get("at"), "traders": len(snap.get("traders", [])), "coins": rows, "biggest": biggest[:12],
            "net_usd": sum(c["long_usd"] - c["short_usd"] for c in by.values())}


def changes(prev: dict[str, Any] | None, cur: dict[str, Any], min_usd: float) -> list[dict[str, Any]]:
    """Positions opened, closed, flipped, added to or cut by at least `min_usd` between two snapshots."""
    if not prev:
        return []
    old = {(t["addr"], p["coin"]): p for t in prev.get("traders", []) for p in t["positions"]}
    seen = {t["addr"] for t in prev.get("traders", [])}
    out = []
    for t in cur.get("traders", []):
        if t["addr"] not in seen:
            continue  # new on the list: its positions are not news
        now = {p["coin"]: p for p in t["positions"]}
        for coin in {c for (a, c) in old if a == t["addr"]} | set(now):
            a, b = old.get((t["addr"], coin)), now.get(coin)
            if a and b and a["side"] != b["side"]:
                kind, usd, sd = "flipped", b["usd"], b["side"]
            elif b and not a:
                kind, usd, sd = "opened", b["usd"], b["side"]
            elif a and not b:
                kind, usd, sd = "closed", a["usd"], a["side"]
            elif a and b and abs(b["usd"] - a["usd"]) >= min_usd and abs(b["usd"] - a["usd"]) >= 0.25 * a["usd"]:
                kind, usd, sd = ("added" if b["usd"] > a["usd"] else "cut"), abs(b["usd"] - a["usd"]), b["side"]
            else:
                continue
            if usd >= min_usd:
                out.append({"chain": "hl", "asset": coin, "kind": kind, "side": sd, "usd": usd, "rank": t["rank"],
                            "addr": t["addr"], "name": t["name"], "seen": cur["at"]})
    return out
