"""The pop-up with a ding on every screen (ui/src/components/BigMoment.tsx, GET /api/top-alerts): only the few moments worth
looking up for. Two kinds, no AI: a top release within `lead_minutes` (config/events.yaml, `top:`) and a very large insider
move the on-chain feed just saw (config/onchain.yaml, `pop_up:`). An insider move is context, not a signal (D-167).
"""

from __future__ import annotations

from typing import Any

STABLES = {"USDT", "USDC", "DAI"}
HINT = "A hint, not a signal."


def releases(events: list[dict[str, Any]], cfg: dict[str, Any], now: float) -> list[dict[str, Any]]:
    """Top events (rows of events.upcoming) that start within the lead time. Releases of the same minute are one pop-up."""
    top = cfg.get("top") or {}
    lead = float(top.get("lead_minutes", 10)) * 60
    due: dict[int, dict[str, str]] = {}
    for e in events:
        if not 0 < e["start"] - now <= lead:
            continue
        title = e["title"].lower()
        rule = next((r for r in top.get("events") or [] if any(str(m).lower() in title for m in r["match"])), None)
        if rule:
            due.setdefault(e["start"], {})[rule["label"]] = rule.get("note", "")
        elif e["source"] == "config/events.yaml":  # typed in by hand, so it matters
            due.setdefault(e["start"], {})[e["title"]] = ""
    return [{"id": f"event:{start}", "kind": "event", "title": " and ".join(names), "note": next(iter(names.values())), "start": start}
            for start, names in sorted(due.items())]


def _usd(v: float) -> str:
    return f"${v / 1e9:.1f}B" if v >= 1e9 else f"${v / 1e6:.0f}M"


def _move(r: dict[str, Any]) -> tuple[str, str]:
    what = f"{_usd(r['usd'])} of {r['asset']}"
    if r.get("risk"):
        return f"{what} moved by a flagged wallet", f"The wallet is on a public warning list. {HINT}"
    if r["flow"] == "to exchange":
        why = "Dollars on an exchange can buy coins." if r["asset"] in STABLES else "Coins on an exchange can be sold."
        return f"{what} sent to {(r.get('to') or {}).get('owner') or 'an exchange'}", f"{why} {HINT}"
    why = "Dollars that leave can no longer buy there." if r["asset"] in STABLES else "Coins that leave are harder to sell quickly."
    return f"{what} left {(r.get('from') or {}).get('owner') or 'an exchange'}", f"{why} {HINT}"


def _trader(e: dict[str, Any]) -> str:
    usd, pos = _usd(e["usd"]), f"{e['asset']} {e['side']}"
    did = {"opened": f"opened a {usd} {pos}", "closed": f"closed a {usd} {pos}", "flipped": f"flipped to a {usd} {pos}",
           "added": f"added {usd} to their {pos}", "cut": f"cut their {pos} by {usd}"}
    return f"Top trader #{e['rank']} {did.get(e['kind'], f'changed their {pos} by {usd}')}"


def insider(moves: list[dict[str, Any]], trades: list[dict[str, Any]], cfg: dict[str, Any], now: float) -> list[dict[str, Any]]:
    """Very large moves the on-chain feed saw in the last minutes, largest first. A price of None means the size is unknown."""
    lim = cfg.get("pop_up") or {}
    oldest = now - float(lim.get("fresh_minutes", 10)) * 60
    out = []
    for r in moves:
        big = (r.get("usd") or 0) >= float(lim.get("exchange_usd", 50e6))
        if big and r["seen"] >= oldest and (r.get("risk") or r.get("flow") in ("to exchange", "from exchange")):
            title, note = _move(r)
            out.append((r["usd"], {"id": f"move:{r['id']}:{r.get('log', '')}", "kind": "insider", "title": title, "note": note, "start": None}))
    for e in trades:
        if (e.get("usd") or 0) >= float(lim.get("trader_usd", 20e6)) and e["seen"] >= oldest:
            out.append((e["usd"], {"id": f"trade:{e['addr']}:{e['asset']}:{int(e['seen'])}", "kind": "insider", "title": _trader(e),
                                   "note": f"One of Hyperliquid's best accounts. {HINT}", "start": None}))
    return [item for _, item in sorted(out, key=lambda x: -x[0])]
