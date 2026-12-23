"""Weekend Snapback rebuild from the raw hourly files. Event list per weekend, name, hour; then 30 versions; then the monthly chain."""
import glob, os, itertools, numpy as np, pandas as pd
from pathlib import Path
R = Path(__file__).resolve().parents[2]; OUT = Path(__file__).parent / "data"
O, C, Q, F = {}, {}, {}, {}
for f in sorted(glob.glob(str(R / "round19/frontier/data/tradfi/*.parquet"))):
    s = os.path.basename(f)[:-8]; d = pd.read_parquet(f, columns=["o", "c", "qv", "fund"]); O[s], C[s], Q[s], F[s] = d.o, d.c, d.qv, d.fund
O, C, Q, F = (pd.DataFrame(x).astype(float) for x in (O, C, Q, F)); F = F.fillna(0)
ix = pd.date_range(O.index[0], O.index[-1], freq="h"); O, C, Q, F = (x.reindex(ix) for x in (O, C, Q, F))
sats = [t for t in ix if t.dayofweek == 5 and t.hour == 0 and t >= pd.Timestamp("2026-01-01", tz="UTC")]
EXH = {"Sun23": 47, "Mon09": 57, "Mon14": 62}
def run(rel, x, ex, cost=0.0015, minq=5e5, slots=10, first=3, last=43, cap=0.4, nob=None, noh=None, anchor=1, sgn=1, delay=0):
    tr = []
    for s0 in sats:
        a = s0 + pd.Timedelta(hours=anchor)
        if a not in O.index: continue
        A = O.loc[a]; vol = Q.loc[s0 - pd.Timedelta(days=4):s0 - pd.Timedelta(hours=1)]
        q = vol.sum() / 4; ok = A.notna() & (q >= minq) & (vol.notna().sum() >= 90); te = s0 + pd.Timedelta(hours=EXH[ex]); held = {}
        if te not in O.index: continue
        for h in range(first, last + 1):
            t = s0 + pd.Timedelta(hours=h)
            m = (C.loc[t - pd.Timedelta(hours=1)] / A - 1)[ok]; mm = m - m.median() if rel else m
            z = mm[(mm.abs() >= x) & (m.abs() < cap) & ~mm.index.isin(list(held))].abs().sort_values(ascending=False)
            for s in z.index:
                if len(held) >= slots: break
                p = O.at[t + pd.Timedelta(hours=delay), s]
                if not p > 0: continue
                held[s] = 1; side = -np.sign(mm[s]) * sgn; px = O.at[te, s]
                fu = F.loc[t + pd.Timedelta(hours=1):te, s].sum()
                tr.append((s0, s, t, side, p, px, side * (px / p - 1) - side * fu - cost * (1 + px / p), m[s], Q.at[t, s], te))
    return pd.DataFrame(tr, columns="wk s t side p px r move qh te".split())
days = pd.date_range("2026-01-01", "2026-12-21", tz="UTC")
def daily(tr, slots=10, cost=0.0015):
    r = pd.Series(0.0, days)
    for x in tr.itertuples():
        pts = [x.t] + [d for d in pd.date_range(x.t.floor("D") + pd.Timedelta(days=1), x.te.floor("D")) if d < x.te] + [x.te]
        pr = [x.p] + [O.at[d, x.s] for d in pts[1:-1]] + [x.px]; tot = 0
        for i in range(1, len(pts)):
            g = x.side * (pr[i] - pr[i - 1]) / x.p; tot += g
            if i == len(pts) - 1: g += x.r - tot   # funding and both sides' costs on the last day
            d = pts[i - 1].floor("D")
            if d in r.index: r[d] += g / slots
    return r
def st(r): r = np.asarray(r); e = np.cumprod(1 + r); return 100 * (e[-1] - 1), r.mean() / (r.std() + 1e-12) * 365 ** .5, 100 * (1 - e / np.maximum.accumulate(np.maximum(e, 1))).max()
def chain(D, by="sh"):
    mo = days.month.to_numpy(); out = pd.Series(0.0, days); pk = {}
    for m in range(7, 13):
        k = max(D, key=lambda k: st(D[k][mo < m])[1]); out[mo == m] = D[k][mo == m]; pk[m] = k
    return out[mo >= 7], pk
if __name__ == "__main__":
    D, TR = {}, {}
    for rel, x, ex in itertools.product([0, 1], [.015, .02, .03, .04, .06], EXH):
        TR[rel, x, ex] = run(rel, x, ex); D[rel, x, ex] = daily(TR[rel, x, ex])
    pd.to_pickle((D, TR), OUT / "wk.pkl")
    for k in D: a, s, dd = st(D[k]); print(k, len(TR[k]), round(a, 1), round(s, 2), round(dd, 1), end=" ; ")
    c, pk = chain(D); print("\nchain", np.round(st(c), 2), pk); print({m: round(100 * g.sum(), 1) for m, g in c.groupby(c.index.month)})
    t = pd.concat([TR[k][(TR[k].wk.dt.month == m)] for m, k in pk.items()]); print("trades", len(t), "win", (t.r > 0).mean().round(3), "mean", t.r.mean().round(4))
    w = t.groupby("wk").r.sum() / 10; print("weekends", len(w), "won", (w > 0).sum(), "t", round(w.mean() / w.std() * len(w) ** .5, 2), "best3", w.nlargest(3).round(3).to_dict(), "without", round(w.sum() - w.nlargest(3).sum(), 3))
    t.to_pickle(OUT / "wk_tr.pkl"); c.to_pickle(OUT / "wk_c.pkl")
    lab = pd.read_csv(R / "round20/statarb/returns_weekend_snapback.csv", parse_dates=["date"]).set_index("date").ret; cc = c.copy(); cc.index = cc.index.tz_localize(None)
    print("corr", np.corrcoef(lab.reindex(cc.index).fillna(0), cc)[0, 1].round(3), {m: round(100 * g.sum(), 1) for m, g in lab.groupby(lab.index.month)}, np.round(st(lab), 2))
