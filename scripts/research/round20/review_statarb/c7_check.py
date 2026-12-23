"""Crash Net: (1) 40 random trades recomputed from raw 1h and 15m files without the event table, (2) account value marked at every 15m bar low, (3) memecoins kept in, (4) worst bars."""
import numpy as np, pandas as pd
from c3_sim import *
from c5_picks import OWN, LAB
P2 = Path(__file__).resolve().parents[2] / "round16/p2_data"; yr = idx.year.to_numpy(); k = yr > 2020; ix2 = idx[k]
D = {5: 0, 7: 1, 10: 2, 14: 3, 20: 4}
def trades(e, P):
    r = np.zeros(ND); T = []
    for y, p in P.items():
        q, t = sim(e, *p, trades=True); r[yr == y] = q[yr == y]; t = t[pd.to_datetime(t.ts, unit="s").dt.year == y].copy(); t["H"] = p[1]; t["six"] = p[4]; T.append(t)
    return r[k], pd.concat(T).reset_index(drop=True)
def show(n, r): s = stats(r); print(f"{n:22s} {s['cagr']:5.1f}% SR {s['sh']:.2f} dd {s['dd']:4.1f} | ", " ".join(f"{y}:{v:.0f}" for y, v in years(r, ix2).items()))
e = load(); uni = pd.read_parquet(OUT / "uni.parquet").set_index(["sym", "day"])
for nm, P in (("own", OWN), ("lab", LAB)):
    r, t = trades(e, P)
    if nm == "own":
        bad = 0; mx = 0
        for x in t.sample(40, random_state=7).itertuples():
            T = pd.Timestamp(x.ts, unit="s", tz="UTC"); d0 = T.floor("D"); m = MS[x.mi]
            h = pd.read_parquet(P2 / x.ex / "1h" / f"{x.sym}.parquet", columns=["close", "quote_volume"]); h = h[h.index < d0]
            v = np.log(h.close).diff().iloc[-720:].std(); med = h.quote_volume.resample("D").sum().iloc[-14:].median()
            b = pd.read_parquet(P2 / x.ex / "15m" / f"{x.sym}.parquet"); o = b.open[T]; L = o * (1 - m * v); tgt = L + .8 * (o - L)
            path = b.loc[T + pd.Timedelta(minutes=15): T + pd.Timedelta(hours=x.H)]; hold = path.iloc[:-1]; z = hold.index[hold.high >= tgt * 1.001]
            X = tgt if len(z) else path.open.iloc[-1]; te = z[0] if len(z) else path.index[-1]
            f = pd.read_parquet(P2 / x.ex / "funding" / f"{x.sym}.parquet").rate; f = f[(f.index.round("min") > T) & (f.index.round("min") <= te)].sum()
            c = .0002 if len(z) else .0005 + (.0002 if x.sym in MAJ else .001); ret = X / L - 1 - .0002 - c * X / L - f
            ok = b.low[T] <= L * .999 and abs(ret - x.ret) < 1e-6 and abs(med / uni.loc[(x.sym, d0)].med - 1) < 1e-6; bad += not ok; mx = max(mx, abs(ret - x.ret))
            if not ok: print("  differs", x.sym, T, round(ret, 5), round(x.ret, 5), len(path))
        print("40 random trades recomputed from raw bars: differ", bad, "largest gap", mx)
    G = {}   # unrealised result at each bar low, all open trades together (every coin at its low at once: the worst case)
    for (ex, sym), g in t.groupby(["ex", "sym"]):
        lo = pd.read_parquet(P2 / ex / "15m" / f"{sym}.parquet", columns=["low"]).low; u = {"ns": 10**9, "us": 10**6, "ms": 1000, "s": 1}[lo.index.unit]; lt = lo.index.asi8 // u; lv = lo.to_numpy(float)
        for x in g.itertuples():
            i = np.searchsorted(lt, x.ts); j = np.searchsorted(lt, max(x.end, x.ts + 900))
            for a in range(i, j): G[lt[a]] = G.get(lt[a], 0) + x.w * (lv[a] / x.lim - 1)
    G = pd.Series(G).sort_index(); done = t.assign(p=t.ret * t.w).groupby("end").p.sum().sort_index(); eq = (1 + done).cumprod(); E = pd.Series(G.index.map(lambda s: eq.asof(s) if s >= eq.index[0] else 1.0), G.index)
    peak = eq.cummax().reindex(G.index, method="ffill").fillna(1.0); dd = 1 - E * (1 + G) / peak
    q = dd.groupby(pd.to_datetime(dd.index, unit="s").strftime("%Y-%m-%d")).max().nlargest(6)
    print(nm, "fall from the peak marked at bar lows:", (100 * q).round(1).to_dict(), "| most invested", round(t.groupby("ts").w.sum().max(), 2))
    print("   exits: at target", round(t.rs.mean(), 2), "| mean of target exits", round(t.ret[t.rs == 1].mean(), 4), "time exits", round(t.ret[t.rs == 0].mean(), 4))
m = load("ev_0.001_0_memes.parquet"); me = set(pd.read_csv(OUT / "memes.csv").iloc[:, 0]); m["slip"] = np.where(m.sym.isin(me), .01, m.slip)
for nm, P in (("own", OWN), ("lab", LAB)): show(nm + " with memecoins", trades(m, P)[0])
# how close was the choice?
M = np.load(OUT / "V_ev_0.001_0.npy"); import itertools; K = list(itertools.product(SETS, HS, [20, 40, 100], [1, 0], [0, 1])); 
for y in range(2021, 2027):
    A = M[:, yr < y]; s = A.mean(1) / A.std(1) * 365 ** .5; o = np.argsort(-s); nx = np.array([100 * (np.prod(1 + M[i, yr == y]) - 1) for i in o]); print(y, "lab pick ranks", int(np.where(o == K.index(LAB[y]))[0][0]) + 1, "of 384, Sharpe", round(s[K.index(LAB[y])], 2), "best", round(s[o[0]], 2), "| next year: top 20 versions", nx[:20].min().round(1), "to", nx[:20].max().round(1), "all versions median", np.median(nx).round(1), "share losing", (nx < 0).mean().round(2))
