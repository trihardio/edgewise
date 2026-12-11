"""Self-check for the F3 test: the notice parser on hand-made notices and the trade call on a hand-made bar path.
Run: .venv/bin/python scripts/research/crypto_round12/delist_venues/selfcheck.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import parse as P
import run as RUN

lib = RUN.lib


def note(venue, title, desc="", n=-1, t_a=1_700_000_000_000, t_b=1_700_000_100_000):
    return {"venue": venue, "n": n, "title": title, "desc": desc, "url": "", "t_a": t_a, "t_b": t_b, "tags": ""}


# ── parser ──
r = P.classify(note("bybit", "Delisting of FOOUSDT Perpetual Contract", "Bybit will be delisting the FOOUSDT Perpetual Contract at Dec 11, 2026, 9:00AM UTC."))
assert [(x["coin"], x["kind"], x["keep"]) for x in r] == [("FOO", "perp", True)], r
r = P.classify(note("bybit", "Delisting of 1000BARUSDT Perpetual Contract", "Bybit will be delisting the 1000BARUSDT Perpetual Contract"))
assert r[0]["coin"] == "BAR" and r[0]["symbol_usdt"] == "1000BARUSDT", r
r = P.classify(note("bybit", "Delisting of AAA, BBB and CCC", "Bybit will be delisting the AAA/USDT, BBB/USDT and CCC/USDC trading pairs."))
assert {x["coin"]: x["keep"] for x in r} == {"AAA": True, "BBB": True, "CCC": False}, r
assert not P.classify(note("bybit", "Delisting of ZZZ on Bybit Alpha"))[0]["keep"]
assert not P.classify(note("bybit", "Discontinuation of ZZZ as Collateral and Lending Asset"))[0]["keep"]
assert not P.classify(note("bybit", "Delisting of Certain Leveraged Tokens"))[0]["keep"]
r = P.classify(note("okx", "OKX to delist FOO margin trading pairs and perpetual futures"))
assert [(x["coin"], x["kind"], x["keep"]) for x in r] == [("FOO", "perp", True)], r
assert not P.classify(note("okx", "OKX to delist FOO margin trading pairs"))[0]["keep"]
assert not P.classify(note("okx", "OKX to delist EOS and ETC expiry futures"))[0]["keep"]
assert not P.classify(note("bybit", "Delisting of STRAXUSDT Perpetual Contract", "Due to STRAX token swap in March, Bybit will delist the STRAXUSDT Perpetual Contract"))[0]["keep"]
# notice time = the later stamp; a gap over 24 h is flagged, a missing publishTime is flagged "single"
t, f = P.stamps({"t_a": 1_700_000_000_000, "t_b": 1_700_000_100_000})
assert t == pd.Timestamp(1_700_000_100_000, unit="ms", tz="UTC") and f == "ok"
assert P.stamps({"t_a": 1_700_000_000_000, "t_b": 1_700_000_000_000 + 25 * 3_600_000})[1] == "conflict"
assert P.stamps({"t_a": 1_700_000_000_000, "t_b": None})[1] == "single"
assert RUN.title_coins("Binance Will Extend the Monitoring Tag to Include BANK, INIT, MITO, ONE, THE & ZIL, Remove the Seed Tag for MON") == ["BANK", "INIT", "MITO", "ONE", "THE", "ZIL"]
assert RUN.title_coins("Binance Futures Will Delist PTBUSDT and MITOUSDT USDⓈ-M Perpetual Contracts (2026-10-23)") == ["PTB", "MITO"]


# ── trade call: 60 flat hourly bars (high 101, low 99 -> ATR24 = 2, stop = entry + 4), a path down to 90 ──
def coin(o, h, l, c, start="2023-01-01"):
    idx = pd.date_range(start, periods=len(o), freq="h", tz="UTC", name="time")
    return lib.Coin("TEST", pd.DataFrame({"open": o, "high": h, "low": l, "close": c, "quote_volume": 1.0}, index=idx), None), idx


n = 110
o = np.full(n, 100.0); h = o + 1; l = o - 1; c = o.copy()
c[30:n] = np.linspace(97, 70, n - 30)
o[31:n] = c[30:n - 1]; h[30:n] = np.maximum(o[30:n], c[30:n]) + 0.5; l[30:n] = np.minimum(o[30:n], c[30:n]) - 0.5
cn, idx = coin(o, h, l, c)
t = idx[29] + pd.Timedelta(minutes=10)                 # notice 10 min into bar 29 -> entry = bar 30 (starts 50 min later, >= 5 min)
assert lib.entry_hour(t) == idx[30] and lib.entry_hour(idx[29] + pd.Timedelta(minutes=56)) == idx[31]
assert abs(cn.atr24(t) - 2.0) < 1e-12
res = RUN.trade(cn, t, pd.Timestamp("2030-01-01", tz="UTC"))
assert res["status"] == "traded" and res["reason"] == "time" and res["held_h"] == 72.0, res
ent, ext = 100 * 0.997, c[30 + 71] * 1.003
want = 1 - ext / ent - 0.0005 - 0.0005 * ext / ent - 0.0001 * 72 / 8     # no funding file: 0.01% per 8 h against the short
assert abs(res["ret"] - want) < 1e-12 and abs(res["R"] - want / 0.04) < 1e-9, (res, want)
assert res["R2"] < res["R"]                                              # 2x costs are worse
# a spike through the stop at bar 40: exit at the stop, R close to -1 plus costs
h2 = h.copy(); h2[40] = 105
cn2, _ = coin(o, h2, l, c)
r2 = RUN.trade(cn2, t, pd.Timestamp("2030-01-01", tz="UTC"))
assert r2["reason"] == "stop" and r2["R"] < -1.0 and r2["held_h"] == 10.0, r2
# data that ends before the hold does, in the days before "now" -> incomplete, not a trade
cn3, idx3 = coin(o[:60], h[:60], l[:60], c[:60], start="2026-11-20")
r3 = RUN.trade(cn3, idx3[29] + pd.Timedelta(minutes=10), idx3[59] + pd.Timedelta(hours=2))
assert r3["status"] == "incomplete_hold", r3
# the same data ending long before "now" -> the perp stopped trading: a trade that exits at the last close
r4 = RUN.trade(cn3, idx3[29] + pd.Timedelta(minutes=10), idx3[59] + pd.Timedelta(days=9))
assert r4["status"] == "traded" and r4["reason"] == "halted", r4
print("selfcheck F3: all checks passed")
