"""Two-key boxes on 30-day VIX futures (what SVXY and VXX hold; real settlements 2006-26). In at the settlement after the signal day. 10 bps a side, 1 bp a day for the roll, size 0.3x notional."""
import itertools
from panel import *
P = pd.read_parquet(H / "data/panel.parquet"); ex = P.spx - P.rf; bv = (P.vx.rolling(252).cov(ex) / ex.rolling(252).var()).shift(1).clip(-8, 0)
kv = pct(P.VIX); K = {c: pct(P[c]) for c in ("RC21", "RC63", "COR1M", "COR3M")}; Z = .3
Y = {0: P.vx.fillna(0), 1: (P.vx - bv.shift(1) * ex).fillna(0)}
def sr(x): return x.mean() / x.std() * 252 ** .5 if x.std() > 0 else np.nan
def run(w, hedge, cm=1.0):
    h = w.shift(1).fillna(0) * Z; g = h.shift(1).fillna(0) * Y[hedge]; hb = h * bv.fillna(0) if hedge else h * 0
    return g - cm * (h.diff().abs().fillna(0) * .001 + h.abs() * .0001 + hb.diff().abs().fillna(0) * .0001)
V = {}
for c, (vs, vt), (cs, ct), dr, he in itertools.product(K, [(a, b) for a in "<>" for b in (.3, .5, .7)], [(a, b) for a in "<>" for b in (.3, .5, .7)], (-1, 1), (0, 1)):
    a = kv < vt if vs == "<" else kv > vt; b = K[c] < ct if cs == "<" else K[c] > ct; V[(c, vs, vt, cs, ct, dr, he)] = run((a & b) * float(dr), he)
X = pd.DataFrame(V).loc["2006-09":].astype("float32"); E = (("2006", "2012"), ("2013", "2018"), ("2019", "2026"))
T = pd.DataFrame({k: [sr(X[k].loc[a:b]) for a, b in E] for k in X}).T; T.columns = ["a", "b", "c"]; T["days"] = (X != 0).sum(); T["pct_yr"] = X.mean() * 25200; T["worst"] = X.min() * 100
T["min"] = T[["a", "b", "c"]].min(axis=1); print("versions", len(T), "above zero", (T[["a", "b", "c"]] > 0).mean().round(2).to_dict(), "all three above .2:", int((T["min"] > .2).sum()), "era corr", T[["a", "b", "c"]].corr().round(2).values[np.triu_indices(3, 1)])
print(T.sort_values("min", ascending=False).head(16).round(2).to_string())
for he in (0, 1, None):
    cols = [c for c in X if he is None or c[-1] == he]; o1, o2, pk = [], [], []
    for y in range(2010, 2027):
        p = X[cols].loc[:str(y - 1)]; q = (p.mean() / p.std() * 252 ** .5).where((p != 0).sum() > 100).sort_values(ascending=False); pk.append(q.index[0]); o1.append(X[q.index[0]].loc[str(y)]); o2.append(X[q.index[:20]].loc[str(y)].mean(axis=1))
    for n, x in (("best", pd.concat(o1)), ("top20", pd.concat(o2))): print("hedged" if he else "raw" if he == 0 else "any", n, "Sharpe", round(sr(x), 2), "2019+", round(sr(x["2019":]), 2), "%/yr", round(x.mean() * 25200, 1), "worst day", round(x.min() * 100, 1), {int(a): round(float(b) * 100, 1) for a, b in x.groupby(x.index.year).sum().items()})
    print(pk[::5])
f = sr(X[("RC21", "<", .5, ">", .5, -1, 1)]); W = ((kv < .5) & (K["RC21"] > .5)).loc["2006-09":]; g = np.random.default_rng(1); y = Y[1].loc["2006-09":].to_numpy(); w = W.to_numpy(float); n = len(w)
def s(v): h = -np.r_[0, 0, v[:-2]] * Z; return sr(pd.Series(h * y - np.abs(np.diff(h, prepend=0)) * .001 - np.abs(h) * .0001))
z = np.array([s(np.roll(w, g.integers(300, n - 300))) for _ in range(1000)]); print("VIX low, corr high, short hedged VX: Sharpe", round(f, 2), "random timing as good", (z >= f).mean(), "episodes", int((np.diff(w) > 0).sum()), "days", int(w.sum()))
x = X[("RC21", "<", .5, ">", .5, -1, 0)]; print("raw by year", {int(a): round(float(b) * 100, 1) for a, b in x.groupby(x.index.year).sum().items()})
T.reset_index().astype(str).assign(step="vxbox").to_csv(H / "data/trials_vxbox.csv", index=False)
