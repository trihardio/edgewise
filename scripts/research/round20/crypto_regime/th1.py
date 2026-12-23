"""Market-wide UP spikes: what the alt basket and bitcoin do after, entry at the next hourly open. Net = 0.30% round trip for alts, 0.14% bitcoin."""
from hr import *
M = market(); U = uni80(); o = C.L("open", "r"); f90 = pd.read_parquet(D / "facts.parquet").corr90.rolling(730, min_periods=180).rank(pct=True).shift(1)
st = f90.reindex(C.idx.tz_localize(None).normalize()).to_numpy(); HS = (4, 8, 24, 48, 72, 120); rows = []; keep = []
for w in (1, 2, 4, 8, 24):
    x = M.mk.rolling(w).sum(); sd = M.mk.rolling(720, min_periods=400).std().shift(w) * w ** .5; z = (x / sd).to_numpy()
    for k in (3, 4, 6):
        for sg in (1, -1):
            t = np.flatnonzero((sg * z >= k) & (M.n.to_numpy() >= 20)); ev = []; last = -999
            for q in t:                                       # one event a day at most
                if q - last >= 24 and q + 122 < C.T: ev.append(q); last = q
            for q in ev:
                c = np.flatnonzero(U[:, q // 24]); p = np.asarray(o[c][:, q + 1]) if False else np.array([o[i, q + 1] for i in c]); r = {}
                for h in HS: r[h] = np.nanmean(np.array([o[i, q + 1 + h] for i in c]) / p - 1)
                b = o[C.BTC, q + 1]; keep.append(dict(w=w, k=k, sg=sg, t=q, st=st[q], **{f"a{h}": r[h] for h in HS}, **{f"b{h}": o[C.BTC, q + 1 + h] / b - 1 for h in HS}))
E = pd.DataFrame(keep); E["y"] = C.idx[E.t].year; E.to_parquet(D / "th1.parquet")
g = E.groupby(["sg", "w", "k"]); a = g[[f"a{h}" for h in HS] + ["b24", "b72"]].mean() * 100; a["n"] = g.size(); print(a.round(2).to_string())
