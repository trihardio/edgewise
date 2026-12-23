"""Weak-market book: after breadth washes out and turns, buy a basket of 20 liquid stocks at the next session's close and hold. What kind, how long, how many separate events? 1.8% round trip charged."""
from dial import *
F, Y, cash, idx = load(); m = pd.read_pickle(R19 / "idx52w/data/panel.pkl"); C, Rr, V = m["C"], m["R"], m["V"]; del m
Cf = C.ffill(limit=60).astype("float32"); val = (Rr * V).fillna(0).astype("float32"); v20 = val.rolling(20).mean(); act = C.notna().rolling(20).sum() >= 18; age = C.notna().cumsum(); r = Cf.pct_change(fill_method=None)
liq = (act & (v20 >= 1e9) & (Rr.ffill(limit=20) >= 60) & (age >= 260)); vol = r.rolling(60, min_periods=40).std()
K = {"fell most 60d": -(Cf / Cf.shift(60) - 1), "most volatile": vol, "biggest value": v20, "near high": Cf / Cf.rolling(250, min_periods=200).max(), "12m strength": (Cf / Cf.shift(250) - 1) / vol, "all": None}
b5 = F.br50.ewm(span=5).mean(); y20 = Y.ID10.diff(20) < 0; adv = F.adv.ewm(span=5).mean()
TR = {}
for lo in (.12, .18, .25):
    for up in (.05, .1): TR[f"under {lo} then +{up}"] = (b5.rolling(20).min() < lo) & (b5 > b5.rolling(20).min() + up)
    TR[f"under {lo}, 60% rise 5d"] = (b5.rolling(20).min() < lo) & (adv > .15)
for c in (.15, .25, .35): TR[f"crash day {c}"] = F.crash > c
def events(s, gap=40):
    t = np.where(s.fillna(False).to_numpy())[0]; o = []; last = -999
    for x in t:
        if x - last >= gap and idx[x] >= pd.Timestamp("2004-01-01") and x < len(idx) - 5: o.append(x); last = x
    return o
Cn, Ln = Cf.to_numpy(float), liq.to_numpy(); KK = {k: (None if v is None else v.where(liq).to_numpy(float)) for k, v in K.items()}; o = []; rng = np.random.default_rng(0)
def ret(t, k, h):
    if KK[k] is None: j = np.where(Ln[t])[0]
    else: q = np.where(np.isfinite(KK[k][t]), KK[k][t], -np.inf); j = np.argsort(-q)[:20]; j = j[np.isfinite(q[j])]
    if len(j) < 5: return np.nan
    e = min(t + 1 + h, len(idx) - 1); return np.nanmean(Cn[e, j] / Cn[t + 1, j] - 1) - .018
rand = {(k, h): np.array([ret(t, k, h) for t in rng.integers(np.searchsorted(idx, pd.Timestamp("2004-06-01")), len(idx) - 70, 300)]) for k in K for h in (10, 20, 40, 60)}
for n, s in TR.items():
    ev = events(s)
    for k in K:
        for h in (10, 20, 40, 60):
            x = np.array([ret(t, k, h) for t in ev]); x = x[np.isfinite(x)]; yr = np.array([idx[t].year for t in ev])[:len(x)]; o.append((n, k, h, len(x), 100 * x.mean(), 100 * np.median(x), 100 * (x > 0).mean(), x.mean() / x.std() * len(x) ** .5, 100 * x[yr < 2015].mean() if (yr < 2015).any() else np.nan, 100 * x[yr >= 2015].mean(), 100 * np.nanmean(rand[(k, h)])))
T = pd.DataFrame(o, columns="trigger kind hold n mean median win t early late random".split()); T.to_csv(D / "rebound.csv", index=False); print(len(T), "versions"); print(T.sort_values("t", ascending=False).head(14).round(1).to_string(index=False)); print(T.groupby("kind")[["mean", "win", "t", "early", "late", "random"]].median().round(1).to_string()); print(T.groupby("trigger")[["n", "mean", "win", "t", "early", "late"]].median().round(1).to_string())
print({n: [str(idx[t])[:7] for t in events(s)] for n, s in TR.items() if n == "under 0.18 then +0.1"})
