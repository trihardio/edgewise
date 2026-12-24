"""Year-High Leaders: the rolling chain again. Choice on accounts of constant size (as the lab), then (a) those returns chained and (b) one real Rp 100 million account from 2013 that switches version each 1 January."""
import itertools
import numpy as np, pandas as pd
from yhl import *
F = feat(); C = Z["C"]; lab, br = gates(); NS = 5; four = np.array([len(x) == 4 for x in SYM]); fn = H / "data/grid_const.pkl"; YR = DAY.year.to_numpy()
with np.errstate(invalid="ignore"):
    core = (F["m50"] > F["m200"]) & (C > F["m50"]) & (F["roc5"] < 20) & (F["val20"] >= 1e9) & four; ex = {k: (C < F["hh22"] - k * F["a22"]) | (C < F["m100"]) for k in (2.5, 3.5)}
G = dict(none=np.ones(len(lab), bool), notbear=lab >= 0, br40=br > .4, br50=br > .5, bull=lab > 0)
sg = lambda v: core & (F["strength"] > v[1]) & (F["near"] >= v[2]) & G[v[0]][:, None]
V = list(itertools.product(G, (1, 1.5, 2, 2.5, 3, 4), (.90, .95), (2.5, 3.5)))
if not fn.exists():
    pd.DataFrame({(*v, q): run(sg(v), ex[v[3]], stopk=5. if v[3] == 2.5 else 4., seed=q, start="2008-01-02", const=True) for v in V for q in range(NS)}).astype("float32").to_pickle(fn)
R = pd.read_pickle(fn).sort_index(axis=1); AV = pd.DataFrame({v: R[v].mean(axis=1) for v in V}); AV.columns = pd.MultiIndex.from_tuples(V); y_ = AV.index.year
f1 = lambda z: round(float(z), 2)
def chain(name, keep, first):
    use = [v for v in V if keep(v)]; ch = {}
    for y in range(2013, 2027): z = AV.loc[(y_ >= first) & (y_ < y), use]; ch[y] = (z.mean() / z.std()).idxmax()
    a = pd.concat([R[ch[y]][R.index.year == y].set_axis(range(NS), axis=1) for y in ch]); each = sorted(f1(stats(a[c])["cagr"]) for c in a)
    s = np.zeros_like(core); e = np.zeros_like(core); k5 = np.full(C.shape, 0, "float32")
    for y, v in ch.items(): m = YR == y; sm = np.roll(m, -1); s[sm] = sg(v)[sm]; e[m] = ex[v[3]][m]; k5[sm] = F["a14"][sm] * (5. if v[3] == 2.5 else 4.)
    B = pd.concat([run(s, e, stopk=1., atr=k5, seed=q, start="2013-01-02") for q in range(NS)], axis=1); eb = sorted(f1(stats(B[c])["cagr"]) for c in B); m = B.mean(axis=1); q = stats(m); w = years(m); b = max(w, key=w.get)
    cnt = pd.Series([str(v) for v in ch.values()]).value_counts().to_dict(); print(f"{name}, choice from {first}: constant size {each[2]} ({each[0]}..{each[-1]}) sharpe {np.median([stats(a[c])['sharpe'] for c in a]):.2f} | real account {eb[2]} ({eb[0]}..{eb[-1]}) sharpe {q['sharpe']} fall {q['dd']} without {b} {100 * ((1 + m[m.index.year != b]).prod() ** (1 / 13) - 1):.1f}\n     {cnt}", flush=True); return a, B
L64 = lambda v: v[0] != "bull" and v[1] in (1, 2, 3, 4)
def save(B, fn):                                                                                              # the middle one of the five real accounts
    m = B.iloc[:, int(np.argsort([stats(B[c])["cagr"] for c in B])[NS // 2])]; m.rename("ret").rename_axis("date").to_csv(H / fn); w = years(m); b = max(w, key=w.get)
    print("     saved", fn, {k: f1(v) for k, v in stats(m).items()}, {k: f1(v) for k, v in w.items()}, "without", b, round(100 * ((1 + m[m.index.year != b]).prod() ** (1 / 13) - 1), 1), "2022 on", {k: f1(v) for k, v in stats(m["2022":]).items()})
a, B = chain("the lab's 64", L64, 2010); save(B, "returns_year_high_leaders_corrected.csv"); a, B = chain("first grid, floors 1 to 2.5", lambda v: v[1] <= 2.5, 2010); save(B, "returns_year_high_leaders_first_grid.csv")
t = pd.DataFrame({v: stats(AV[v][AV.index.year >= 2013]) for v in V if L64(v)}).T.astype(float); t.index.names = list("gfnk"); print(t.groupby("f").median().round(2).to_string()); print("rank by Sharpe 2013 on of the chosen version", int(t.sharpe.rank(ascending=False)[("notbear", 3, .95, 2.5)]), "of 64"); print("Sharpe 2010-12", {str(k): round(v, 2) for k, v in (lambda z: (z.mean() / z.std() * 242 ** .5))(AV.loc[(y_ >= 2010) & (y_ < 2013), [v for v in V if L64(v)]]).nlargest(5).items()})
