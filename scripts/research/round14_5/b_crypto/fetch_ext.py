"""Task 1: extend the shared Binance cache to the latest closed bar, public REST only (no key). Writes ./data/ext/.

Usage: fetch_ext.py <step>  step = spot1d | newcoins | spot1h | funding | perp1h
spot1d : every spot pair whose cached daily bars end 2026-11-27, from 2026-11-20 (overlap for the check) to 2026-12-11.
newcoins: USDT pairs trading now that the cache does not hold: full daily history (for the December PIT list and LDS).
spot1h / funding / perp1h: coins of the PIT top 250 of 2026-10..2026-12 (and BTC, ETH); 1h from 2026-11-27 00:00,
funding from 2026-11-20, perp 1h from 2026-10-31 00:00, to the last closed hour.
A response that is not a JSON list (an API refusal, even with HTTP 200) is logged and dropped.
"""
from __future__ import annotations

import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

import bc

SPOT = "https://api.binance.com/api/v3/klines"
FAPI = "https://fapi.binance.com"
UA = {"User-Agent": "research-client/0.1"}
NOW = pd.Timestamp("2026-12-12 19:00", tz="UTC")  # the last closed 1h bar opens 18:00
D_END = bc.LAST_DAY + pd.Timedelta("1D")          # exclusive
LOG = bc.OUT / "fetch_log.json"
BAD: list = []


def get(url: str):
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                x = json.loads(r.read())
            if isinstance(x, list):
                return x
            BAD.append({"url": url, "payload": str(x)[:200]})
            return None
        except Exception as e:  # noqa: BLE001
            if k == 3:
                BAD.append({"url": url, "error": str(e)[:200]})
                return None
            time.sleep(2 * (k + 1))


def klines(base: str, sym: str, tf: str, start: pd.Timestamp, end: pd.Timestamp, limit: int) -> pd.DataFrame:
    rows, t = [], int(start.timestamp() * 1000)
    e = int(end.timestamp() * 1000) - 1
    while t <= e:
        x = get(f"{base}?symbol={sym}&interval={tf}&startTime={t}&endTime={e}&limit={limit}")
        if not x:
            break
        rows += x
        if len(x) < limit:
            break
        t = int(x[-1][0]) + 1
    if not rows:
        return pd.DataFrame()
    d = pd.DataFrame([r[:11] for r in rows]).apply(pd.to_numeric, errors="coerce")
    d.index = pd.to_datetime(d[0].astype("int64"), unit="ms", utc=True)
    d.index.name = "time"
    out = d[[1, 2, 3, 4, 5, 7, 8]].copy()
    out.columns = ["open", "high", "low", "close", "volume", "quote_volume", "trades"]
    if base != SPOT:
        out["taker"] = d[9].to_numpy()
    step = pd.Timedelta(tf.replace("d", "D"))
    out = out[out.index + step <= end]  # closed bars only
    return out[~out.index.duplicated()].sort_index()


def save(kind: str, sym: str, d: pd.DataFrame) -> int:
    if d is None or d.empty:
        return 0
    p = bc.EXT / kind / f"{sym}.parquet"
    p.parent.mkdir(parents=True, exist_ok=True)
    d.to_parquet(p)
    return len(d)


def alive_1d() -> list[str]:
    out = []
    for f in (bc.BV / "spot_1d").glob("*.parquet"):
        if pd.read_parquet(f, columns=["close"]).index.max() >= pd.Timestamp("2026-11-27", tz="UTC"):
            out.append(f.stem)
    return sorted(out)


def universe() -> list[str]:
    m = json.loads((bc.BV / "pit_top250.json").read_text())
    dec = json.loads((bc.OUT / "pit_top250_2026-12.json").read_text()) if (bc.OUT / "pit_top250_2026-12.json").exists() else []
    s = set(m["2026-10"]) | set(m["2026-11"]) | set(dec) | {"BTCUSDT", "ETHUSDT"}
    return sorted(s)


def perp_map(syms: list[str]) -> dict[str, str]:
    import crypto_pit_data as P
    perps = set(json.loads((bc.BV / "um_funding_symbols.json").read_text()))
    perps |= {p.stem for p in (bc.BV / "perp_1h").glob("*.parquet")}
    return {s: p for s in syms if (p := P.perp_of(s, perps))}


def main(step: str) -> None:
    log = json.loads(LOG.read_text()) if LOG.exists() else {}
    t0 = time.time()
    if step == "spot1d":
        syms = alive_1d()
        with ThreadPoolExecutor(6) as ex:
            n = list(ex.map(lambda s: save("spot_1d", s, klines(SPOT, s, "1d", pd.Timestamp("2026-11-20", tz="UTC"), D_END, 1000)), syms))
        log[step] = {"symbols": len(syms), "with_bars": sum(x > 0 for x in n), "bars": sum(n)}
    elif step == "newcoins":
        with urllib.request.urlopen(urllib.request.Request("https://api.binance.com/api/v3/exchangeInfo?permissions=SPOT", headers=UA), timeout=60) as r:
            info = json.loads(r.read())
        trading = sorted(s["symbol"] for s in info["symbols"] if s["quoteAsset"] == "USDT" and s["status"] == "TRADING")
        have = {f.stem for f in (bc.BV / "spot_1d").glob("*.parquet")}
        new = [s for s in trading if s not in have]
        with ThreadPoolExecutor(6) as ex:
            n = list(ex.map(lambda s: save("spot_1d", s, klines(SPOT, s, "1d", pd.Timestamp("2017-08-01", tz="UTC"), D_END, 1000)), new))
        (bc.OUT / "new_spot_pairs.json").write_text(json.dumps(new))
        log[step] = {"trading_usdt": len(trading), "not_in_cache": len(new), "with_bars": sum(x > 0 for x in n)}
    elif step == "spot1h":
        syms = universe()
        with ThreadPoolExecutor(6) as ex:
            n = list(ex.map(lambda s: save("spot_1h", s, klines(SPOT, s, "1h", pd.Timestamp("2026-11-27", tz="UTC"), NOW, 1000)), syms))
        log[step] = {"symbols": len(syms), "with_bars": sum(x > 0 for x in n), "bars": sum(n)}
    elif step in ("funding", "perp1h"):
        pm = perp_map(universe())
        perps = sorted(set(pm.values()))
        if step == "funding":
            def one(p):
                x = get(f"{FAPI}/fapi/v1/fundingRate?symbol={p}&startTime={int(pd.Timestamp('2026-11-20', tz='UTC').timestamp() * 1000)}&limit=1000")
                if not x:
                    return 0
                d = pd.DataFrame({"rate": [float(r["fundingRate"]) for r in x]},
                                 index=pd.to_datetime([int(r["fundingTime"]) for r in x], unit="ms", utc=True))
                d.index.name = "time"
                return save("funding", p, d[d.index < NOW])
        else:
            def one(p):
                return save("perp_1h", p, klines(f"{FAPI}/fapi/v1/klines", p, "1h", pd.Timestamp("2026-10-31", tz="UTC"), NOW, 1500))
        with ThreadPoolExecutor(6) as ex:
            n = list(ex.map(one, perps))
        log[step] = {"perps": len(perps), "with_rows": sum(x > 0 for x in n), "rows": sum(n)}
    log[step]["seconds"] = round(time.time() - t0)
    log[step]["bad"] = BAD[:20]
    log[step]["n_bad"] = len(BAD)
    LOG.write_text(json.dumps(log, indent=1))
    print(step, {k: v for k, v in log[step].items() if k != "bad"})


if __name__ == "__main__":
    main(sys.argv[1])
