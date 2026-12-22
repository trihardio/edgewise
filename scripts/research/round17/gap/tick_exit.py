"""Crash exits of finalist A on trade-by-trade data: a random sample of the exits really taken in the book. Is the assumed fill (mean price of the next
minute) reachable? Prints the gap sold at each delay, minus the gap the book assumed. Usage: tick_exit.py design|sealed N"""
import sys
import numpy as np
import pandas as pd
sys.argv, args = [sys.argv[0], "spot", "0"], sys.argv[1:]
import ticks as T  # noqa: E402
from common import H  # noqa: E402

mode, N = args[0], int(args[1])
tr = pd.read_csv(H / f"inventory_{mode}_trades.csv", parse_dates=["t", "out"])
tr = tr[(tr.out.dt.minute == 30)]                                                   # the engine stamps a crash exit at hh:30
o = pd.read_parquet(H / f"cache/m1out_{mode}.parquet")
o = o[o.x == .015].assign(hr=lambda q: q.t.dt.floor("h"))
tr["hr"] = tr.out.dt.floor("h")
e = tr.merge(o, on=["sym", "hr"], suffixes=("_in", "")).sample(min(N, len(tr)), random_state=17)
rows = []
for k, q in enumerate(e.itertuples()):
    day, a, n = q.t.strftime("%Y-%m-%d"), (q.t - pd.Timedelta(seconds=60)).timestamp() * 1000, 60 + 400
    try:
        A = T.binance("futures/um", q.sym, day, a, a + n * 1000)
        s, m = T.spot_name(q.sym)
        B = T.binance("spot", s, day, a, a + n * 1000, m)
        (la, ha, wa), (lb, hb, wb) = T.grid(A, a, n), T.grid(B, a, n)
    except Exception as x:  # noqa: BLE001
        print(q.sym, day, type(x).__name__, flush=True)
        continue
    r = dict(sym=q.sym, t=q.t, book=1 - q.vpo / q.vso, net=q.net)
    for z in (0, 1, 2, 5, 10, 30, 60, 300):
        i = 60 + z
        r[f"w{z}"], r[f"l{z}"] = (wb[i] - ha[i]) / q.vso, (lb[i] - la[i]) / q.vso
    r["usd10s"] = min(A[(A[:, 0] >= a + 60e3) & (A[:, 0] < a + 70e3), 2].sum(), B[(B[:, 0] >= a + 60e3) & (B[:, 0] < a + 70e3), 2].sum())
    rows.append(r)
    pd.DataFrame(rows).to_parquet(H / f"cache/tick_exit_{mode}.parquet")
t = pd.DataFrame(rows)
print("exits", len(t), "gap assumed in the book %.2f%% (median %.2f%%)" % (t.book.mean() * 100, t.book.median() * 100), "| $ traded in 10 s, thinner leg, median", round(t.usd10s.median()))
for k, l in (("w", "worst price of the second"), ("l", "last price of the second ")):
    print(l, {z: f"{t[f'{k}{z}'].mean()*100:.2f} (med {t[f'{k}{z}'].median()*100:.2f}, >0.7%: {(t[f'{k}{z}'] > .007).mean()*100:.0f}%)" for z in (0, 1, 2, 5, 10, 30, 60, 300)})
