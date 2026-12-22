"""How fast does the gap close? Trade-by-trade files (Binance aggTrades archive, Bybit public trade archive) around a random sample of minute signals.
Usage: ticks.py spot|bybit N. For each event keeps the trades from 60 s before the signal to 240 min after, then writes per-second worst prices.
cache/tick_<venue>.parquet: one row an event and delay."""
import gzip
import io
import shutil
import sys
import urllib.request
import zipfile
import numpy as np
import pandas as pd
from common import H
from fetch1m import spot_name

venue, N = sys.argv[1], int(sys.argv[2])
TMP = H / "cache/tmp"
TMP.mkdir(exist_ok=True)
d = pd.read_parquet(H / f"cache/desk_design_{venue}.parquet") if N else pd.DataFrame(dict(x=[], T=[], hold=[], t=pd.to_datetime([]))) 
d = d[(d.x == .015) & (d["T"] == 24) & (d.hold == 0)]
late, early = d[d.t.dt.year >= 2022], d[d.t.dt.year < 2022]
E = pd.concat([late.sample(min(len(late), N * 2 // 3), random_state=17), early.sample(min(len(early), N // 3), random_state=17)])


def grab(url):
    p = TMP / f"dl_{venue}"
    with urllib.request.urlopen(url, timeout=60) as r, open(p, "wb") as o:
        shutil.copyfileobj(r, o)
    return p


def binance(kind, sym, day, a, b, mult=1.0):
    p = grab(f"https://data.binance.vision/data/{kind}/daily/aggTrades/{sym}/{sym}-aggTrades-{day}.zip")
    z, out = zipfile.ZipFile(p), []
    with z.open(z.namelist()[0]) as f:
        for c in pd.read_csv(f, header=None, usecols=[1, 2, 5], dtype=str, chunksize=400_000):
            c = c[c[5].str[0].str.isdigit()].astype(float)
            t = c[5].to_numpy()
            t = np.where(t > 1e14, t / 1000, t)
            m = (t >= a) & (t < b)
            if m.any():
                out.append(np.c_[t[m], c[1].to_numpy()[m] * mult, c[2].to_numpy()[m] * c[1].to_numpy()[m]])
            if t[0] > b:
                break
    return np.concatenate(out) if out else np.empty((0, 3))


def bybit(sym, day, a, b):
    p = grab(f"https://public.bybit.com/trading/{sym}/{sym}{day}.csv.gz")
    c = pd.read_csv(gzip.open(p), usecols=["timestamp", "price", "size"])
    t = c.timestamp.to_numpy() * 1000
    m = (t >= a) & (t < b)
    q = np.c_[t[m], c.price.to_numpy()[m], (c["size"] * c.price).to_numpy()[m]]
    return q[np.argsort(q[:, 0], kind="stable")]


def grid(q, a, n):
    """last price at or before each second edge, and highest and lowest trade inside each second (last price when no trade)"""
    s = ((q[:, 0] - a) // 1000).astype(int)
    f = pd.DataFrame(dict(s=s, p=q[:, 1])).groupby("s").p.agg(["last", "max", "min"]).reindex(range(n))
    L = f["last"].ffill()
    return L.to_numpy(), f["max"].fillna(L).to_numpy(), f["min"].fillna(L).to_numpy()


if N:
    done = H / f"cache/tick_{venue}.parquet"
    rows = []
    for k, e in enumerate(E.itertuples()):
        day = e.t.strftime("%Y-%m-%d")
        a = (e.t - pd.Timedelta(seconds=60)).timestamp() * 1000                          # e.t = start of the minute after the signal minute
        n = 60 + 4 * 3600
        try:
            A = binance("futures/um", e.sym, day, a, a + n * 1000)
            s, m = spot_name(e.sym)
            B = binance("spot", s, day, a, a + n * 1000, m) if venue == "spot" else bybit(e.sym, day, a, a + n * 1000)
        except Exception as x:  # noqa: BLE001
            print(e.sym, day, type(x).__name__, str(x)[:60], flush=True)
            continue
        if len(A) < 30 or len(B) < 30:
            print(e.sym, day, "few trades", len(A), len(B), flush=True)
            continue
        (la, ha, wa), (lb, hb, wb) = grid(A, a, n), grid(B, a, n)
        g = e.side * (la / lb - 1)
        r = dict(sym=e.sym, t=e.t, side=e.side, cost=e.cost, trades_a=len(A), trades_b=len(B), **{f"g{z}": g[59 + z] for z in (-30, -10, 0, 1, 2, 5, 10, 30, 60)})
        for z in (0, 1, 2, 5, 10, 30, 60):
            i = 60 + z                                                                  # the second in which the order lands
            if e.side > 0:                                                              # sell A at the lowest, buy B at the highest trade of that second
                ea, eb = wa[i], hb[i]
            else:
                ea, eb = ha[i], wb[i]
            c = np.flatnonzero(g[i + 1:n - z - 2] < 0)
            x = i + 1 + (c[0] if len(c) else n - z - 3 - i - 1) + z + 1                 # signal second closed, plus the same delay
            x = min(x, n - 1)
            xa, xb = (ha[x], wb[x]) if e.side > 0 else (wa[x], hb[x])
            r[f"net{z}"] = e.side * (xb / eb - xa / ea) - e.cost
            r[f"mid{z}"] = e.side * (lb[x] / lb[i] - la[x] / la[i]) - e.cost
            r[f"min{z}"] = (x - i) / 60
        rows.append(r)
        pd.DataFrame(rows).to_parquet(done)
        if k % 10 == 0:
            print(k, len(E), flush=True)
    t = pd.DataFrame(rows)
    print("events", len(t))
    for nm, z in (("2020-21", t[t.t.dt.year < 2022]), ("2022-23", t[t.t.dt.year >= 2022])):
        print(nm, "n", len(z), "gap left after s:", {c: round(z[f"g{c}"].mean() * 100, 2) for c in (0, 1, 2, 5, 10, 30, 60)})
        print("   net % (worst price of the second)", {c: f"{z[f'net{c}'].mean()*100:+.2f} win {(z[f'net{c}'] > 0).mean()*100:.0f}%" for c in (0, 1, 2, 5, 10, 30, 60)})
        print("   net % (last price of the second) ", {c: f"{z[f'mid{c}'].mean()*100:+.2f} win {(z[f'mid{c}'] > 0).mean()*100:.0f}%" for c in (0, 1, 2, 5, 10, 30, 60)})
