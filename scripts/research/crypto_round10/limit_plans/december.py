"""The owner's December paper week (1 to 6 Dec 2026) through the history engine (read-only on data/portfolio/paper.json).

The research caches end before December (spot 1h 2026-11-27, perp 1h 2026-10-31), so this script downloads small
Binance USDT-M kline files (public fapi, no key) into data/cache/binance_fapi_dec2026/:
- 1h candles 2026-11-29 .. 2026-12-07 for each coin of the bot's December limit trades (Binance symbols);
- 1d candles (300) for BTCUSDT, and 1d candles (120) for the 2026-11 point-in-time top-100 perps (breadth; December's
  own member list does not exist in the cache, so November's is used: an approximation, said in the report).
Each December limit trade's own plan (limit, stop, target from the ledger's `init`, zone from `setup.zone`, order life
from the first full 1h bar after `placed` to `setup.expires`) is walked by walk2 with every exit version. Costs: perp
taker 0.05% a side, slippage 2 bps BTC/ETH else 10 bps (protocol), funding 0.01% per 8h against the position
(no December funding cached). Compared with the ledger's own result (broker on 1m candles).
"""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request

import lib  # noqa: F401
import numpy as np
import pandas as pd
from lib import EXITS, OUT, exit_args, fill, walk2

import crypto_perp_data as perp
from engine import Bars, Cost
from edgewise.forwardtest import broker
from edgewise.ta import indicators as ind

CACHE = lib.ROOT / "data" / "cache" / "binance_fapi_dec2026"
CACHE.mkdir(parents=True, exist_ok=True)
D1, D7 = 1796083200, 1796083200 + 7 * 86400  # 2026-12-01 and 2026-12-08 00:00 UTC
FAPI = "https://fapi.binance.com/fapi/v1/klines"


def klines(sym: str, tf: str, start: int, limit: int) -> pd.DataFrame | None:
    f = CACHE / f"{sym}_{tf}_{start}_{limit}.json"
    if not f.exists():
        url = f"{FAPI}?symbol={urllib.parse.quote(sym)}&interval={tf}&startTime={start * 1000}&limit={limit}"
        req = urllib.request.Request(url, headers={"User-Agent": "research-script"})
        try:
            raw = urllib.request.urlopen(req, timeout=20).read()
        except Exception as e:  # noqa: BLE001
            print("fail", sym, tf, type(e).__name__)
            return None
        body = json.loads(raw)
        if not isinstance(body, list):  # an error answer sent with HTTP 200: never cache it
            print("refused", sym, str(body)[:80])
            return None
        f.write_text(json.dumps(body))
        time.sleep(0.25)
    body = json.loads(f.read_text())
    if not body:
        return None
    d = pd.DataFrame([[int(x[0]) // 1000, *map(float, x[1:6])] for x in body], columns=["t", "open", "high", "low", "close", "volume"])
    step = {"1h": 3600, "1d": 86400}[tf]
    now = time.time()
    return d[d["t"] + step <= now].set_index("t")  # closed candles only


def trades() -> list[dict]:
    led = json.load(open(lib.ROOT / "data" / "portfolio" / "paper.json"))
    return [x for x in led["trades"] if isinstance(x.get("setup"), dict) and str(x["setup"].get("spec", "")).startswith("limit:")
            and x["opened"] >= D1]


def regime(ts: list[int]) -> pd.DataFrame:
    b = klines("BTCUSDT", "1d", D1 - 299 * 86400, 310)["close"]
    up = (b > b.rolling(200).mean()) & (b > ind.ema(b, 50))
    dn = (b < b.rolling(200).mean()) & (b < ind.ema(b, 50))
    mem = perp.members(100)["2026-11"]
    above = {}
    for c in mem:
        k = klines(c, "1d", D1 - 119 * 86400, 130)
        if k is not None and len(k) >= 60:
            e = ind.ema(k["close"], 50)
            above[c] = (k["close"] > e).where(e.notna())
    A = pd.DataFrame(above)
    brd = A.mean(axis=1).where(A.notna().sum(axis=1) >= 20)
    reg = pd.DataFrame({"btc_up": up, "btc_dn": dn, "breadth": brd})
    reg.index = reg.index + 86400  # stamped at the day's close
    out = []
    for t in ts:
        r = reg[reg.index <= t].iloc[-1]
        out.append(r)
    return pd.DataFrame(out).reset_index(drop=True)


def main() -> None:
    G = broker.guard_cfg()
    tr = trades()
    rows = []
    for x in tr:
        s, ini = x["setup"], x["init"]
        venue, sym = x["symbol"].split(":")
        sym = sym.removesuffix(".P")
        row = {"symbol": x["symbol"], "side": x["side"], "kind": s["kind"], "level": s["level"], "met": s["met"],
               "placed": ini["placed"], "led_r": x["r"], "led_reason": x["reason"], "led_entry": x["entry"]}
        if venue != "BINANCE":
            rows.append(row | {"note": "bybit, not replayed"})
            continue
        k = klines(sym, "1h", D1 - 2 * 86400, 1000)
        if k is None or k.empty:
            rows.append(row | {"note": "no candles"})
            continue
        B = Bars(k.index.tolist(), k["open"].tolist(), k["high"].tolist(), k["low"].tolist(), k["close"].tolist(), 3600)
        sgn = 1 if x["side"] == "long" else -1
        L, stop, target = float(ini["ref"]), float(ini["stop"]), float(ini["target"])
        j0 = int(np.searchsorted(np.asarray(B.ts), ini["placed"], side="left"))  # first full hour after the order went in
        f = fill(sgn, L, stop, target, j0, float(s["expires"]), B)
        row["filled"] = f is not None
        if f is None:
            rows.append(row)
            continue
        j, fp, dist = f
        zone = [float(v) for v in s["zone"]]
        far = min(zone) if sgn > 0 else max(zone)
        slip = 0.0002 if sym in ("BTCUSDT", "ETHUSDT") else 0.0010
        ft = list(range(int(B.ts[0]) - int(B.ts[0]) % 28800, int(B.ts[-1]) + 28800, 28800))
        rate = 0.0001 * sgn  # against the position: a long pays a positive rate, a short a negative one
        cost = Cost(0.0005, slip, ft, [rate * i for i in range(len(ft) + 1)])
        row |= {"fp": fp, "fill_ts": int(B.ts[j]), "last_bar": int(B.ts[-1])}
        for e in EXITS:
            o = walk2(sgn, fp, j, stop, B=B, cost=cost, dist=dist, **exit_args(e, G, far, fp, dist, sgn, target))
            row[f"{e}_r1"], row[f"{e}_why"] = o["r"], o["reason"]
        rows.append(row)
    d = pd.DataFrame(rows)
    reg = regime([int(v) for v in d["placed"]])
    d = pd.concat([d, reg], axis=1)
    d.to_parquet(OUT / "december_replay.parquet")
    print(len(d), "trades;", int(d["filled"].fillna(False).sum()), "filled in the 1h replay")


if __name__ == "__main__":
    main()
