"""Crash Net: how far under water is the average of all versions inside the worst 15 minutes, against the live version?  Marks at each coin's low of the bar."""
import sys, pathlib; sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent; RS = HERE.parents[1] / "round20/review_statarb"; sys.path.insert(0, str(RS))
from c3_sim import *
import itertools
P2 = RS.parents[1] / "round16/p2_data"; keys = list(itertools.product(SETS, HS, [20, 40, 100], [1, 0], [0, 1])); LIVE = ("5/7/10/14", 1, 20, 1, 0); TWELVE = [("5/7/10/14", h, t, 1, 0) for h in HS for t in (20, 40, 100)]
M = np.load(RS / "data/V_ev_0.001_1.npy"); on = idx.year > 2020; ix = {k: i for i, k in enumerate(keys)}; m12 = M[[ix[k] for k in TWELVE]][:, on].mean(0); print("twelve versions (all depths, any hold, any list):", {k: round(float(v), 2) for k, v in stats(m12).items()}, years(m12, idx[on]))
e = load("ev_0.001_1.parquet"); day = e.ts // 86400; big = e.assign(d=day).groupby("d").size().sort_values(ascending=False).head(12).index; days = sorted({int(d) for d in big} | {int(pd.Timestamp(x).timestamp() // 86400) for x in ("2025-10-10", "2021-05-19", "2024-08-05", "2022-06-13")})
LOW = {}
def low(ex, s, a, b):
    if (ex, s) not in LOW: LOW[ex, s] = pd.read_parquet(P2 / ex / "15m" / f"{s}.parquet", columns=["low"]).low.astype("float64")
    q = LOW[ex, s].loc[pd.Timestamp(a, unit="s", tz="UTC"):pd.Timestamp(b, unit="s", tz="UTC")]; return (q.index.as_unit("s").asi8, q.to_numpy())
out = {}
for d in days:
    a, b = d * 86400, d * 86400 + 86400; sub = e[(e.ts >= a - 86400) & (e.ts < b)]; g = {"live": {}, "all": {}, "twelve": {}}
    px = {(x.ex, x.sym): low(x.ex, x.sym, a - 86400, b) for x in sub[["ex", "sym"]].drop_duplicates().itertuples()}; LOW.clear()
    for k in keys[::4] if LIVE in keys[::4] else [LIVE, *keys[::4]]:
        t = sim(sub, *k, trades=True)[1]
        for z in t.itertuples():
            T, L = px[z.ex, z.sym]; i, j = np.searchsorted(T, [z.ts, max(z.end, z.ts + 900)])
            for q in range(i, j):
                if T[q] < a: continue
                v = z.w * (L[q] / z.lim - 1)
                for name in ("live",) * (k == LIVE) + ("all",) * (k in keys[::4]) + ("twelve",) * (k in TWELVE): r = g[name].setdefault(int(T[q]), [0., 0.]); r[0] += z.w; r[1] += v
    n = {"live": 1, "all": len(keys[::4]), "twelve": max(1, sum(k in TWELVE for k in ([LIVE] if LIVE not in keys[::4] else []) + keys[::4]))}
    line = [str(pd.Timestamp(d, unit="D").date())]
    for name in g:
        if g[name]: T0 = min(g[name], key=lambda q: g[name][q][1]); line.append(f"{name}: open {g[name][T0][0] / n[name]:.2f}, mark {100 * g[name][T0][1] / n[name]:.1f}%")
    print(" | ".join(line), flush=True)
