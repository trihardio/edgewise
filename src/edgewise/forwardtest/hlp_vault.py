"""HLP house vault on paper: a deposit in Hyperliquid's own market-making vault, held (round 19, lab "frontier").

There is no rule beyond holding. The return of a step is the lab's formula (`scripts/research/round19/frontier/hlp.py`): the
change in the vault's all-time profit, a gain over the larger money figure and a loss over the mean of the two, so deposits
and withdrawals cannot flatter it. The lab's steps were two weeks; this one steps once a UTC day.

The tested fall of 0.9% is NOT the risk. The real risk is a one-off vault loss or a failure of the exchange or its contract,
which can take most of the deposit in one day and which the past does not show. The vault was also chosen knowing it survived.
Its own 100,000 USDC account in `hlp_vault.json`, under the crypto bot's lock; nothing is deposited anywhere.
"""

from __future__ import annotations

import copy
import json
import logging
import time
import urllib.request
from datetime import UTC, datetime
from typing import Any

from edgewise.data.onchain.hyperliquid import INFO
from edgewise.forwardtest import bot
from edgewise.forwardtest import flow_book as fb

log = logging.getLogger(__name__)
RULE, FILE = "crypto-hlp-vault", "hlp_vault.json"
VAULT = "0xdfc24b077bc1425ad1dea75bcb6f8158e10df303"
HALT = 15.0          # percent under the peak; the reviewer's worst fall is 0.9%, so this only catches a real break
LOCK = 4 * 86_400    # seconds a deposit cannot be withdrawn
STALE = 3600         # seconds the vault's newest figure may be old
TESTED = {"sharpe": 1.16, "year_pct": 13.6, "max_drawdown_pct": 0.9, "window": "2025-01 to 2026-12"}
NOTE = ("The tested fall is not the risk: a one-off vault loss or a failure of the exchange could take most of the deposit "
        "in a day, and the past does not show it.")
BLANK: dict[str, Any] = fb.BLANK | {"vault": None}  # vault: [money, all-time profit] at the last step


def ret(money0: float, profit0: float, money1: float, profit1: float) -> float:
    gain = profit1 - profit0
    after = max(money1 - gain, 0.0)
    return gain / max(max(money0, after) if gain > 0 else (money0 + after) / 2, 1e3)


def read(now: float) -> list[float]:
    """[money in the vault, its all-time profit], in dollars, now."""
    req = urllib.request.Request(INFO, json.dumps({"type": "vaultDetails", "vaultAddress": VAULT}).encode(),
                                 {"Content-Type": "application/json", "User-Agent": "paper-research-reader/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.loads(r.read(4 * 2**20))
    if d["isClosed"]:
        raise RuntimeError("the vault is closed")
    h = dict(d["portfolio"])["allTime"]
    (t, money), (t2, profit) = h["accountValueHistory"][-1], h["pnlHistory"][-1]
    if t != t2 or now - t / 1000 > STALE:
        raise RuntimeError("the vault's figures are old")
    return [float(money), float(profit)]


def step(L: dict[str, Any], vault: list[float], now: float) -> None:
    before = L["equity"]
    if L["vault"]:
        L["equity"] *= 1 + ret(*L["vault"], *vault)
    L["since"], L["last"], L["vault"], L["peak"] = L["since"] or now, now, vault, max(L["peak"], L["equity"])
    if L["equity"] <= L["peak"] * (1 - HALT / 100) and now >= L["since"] + LOCK:
        L["killed"] = now
    w = 0.0 if L["killed"] else 1.0
    L["positions"] = {"HLP": {"qty": 1.0, "price": round(L["equity"], 2), "weight": 1.0}} if w else {}
    L["coins"] = {"HLP": L["equity"] - fb.EQUITY0}
    L["days"].append({"day": datetime.fromtimestamp(now, UTC).date().isoformat(), "t": now, "equity": round(L["equity"], 2),
                      "ret_pct": round(100 * (L["equity"] / before - 1), 4), "price": round(L["equity"] - before, 2),
                      "funding": 0.0, "cost": 0.0, "longs": int(w), "shorts": 0, "gross": w, "net": w})


def tick(now: float | None = None) -> None:
    """The bot loop's one guarded call: one step a UTC day."""
    if not bot.settings()["running"]:
        return
    now = time.time() if now is None else now
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(BLANK) | bot._read(FILE, {})
        if not fb.due(L, now) or bot.lid_closed():
            return
        try:
            step(L, read(now), now)
            L["error"], L["next_try"] = None, 0.0
        except Exception as e:  # a failed read must not stop the bot loop: it is shown and tried again
            log.exception("HLP vault paper job failed")
            L["error"], L["next_try"] = f"{type(e).__name__}: {str(e)[:150]}", now + fb.RETRY
        bot._write(FILE, L)


def status() -> dict[str, Any]:
    """For the API. The fields of flow_book.status. Reads the file only: no network."""
    s = fb.status(FILE, RULE, TESTED)
    return s | {"tier": "MOONSHOT", "venue": "crypto", "halt_pct": HALT, "note": NOTE,
                "positions": [p | {"symbol": "HYPERLIQUID:HLP"} for p in s["positions"]]}
