"""Attack on the account chain of persist.py (15 versions chosen each January on earlier years' Sharpe, 2016 to 2026): 2x costs, a day late, random strong names under the same gate and hold, each year's gain over the
   average liquid stock, the Vote Book beside it. Writes returns_new_three_account.csv."""
import sys; sys.argv = ["persist.py", "none"]
from persist import *
import book as K
z = np.load(D / "persist.npz"); r1, inv, dd = z["r"], z["inv"], pd.DatetimeIndex(z["days"]); y = dd.year.to_numpy()
def chain_(r, pick_from=None, k=15, cost=.016, info=None):
    ch = r if pick_from is None else pick_from; a = np.zeros(len(dd)); old = set()
    for Y in range(2016, 2027):
        s = ch[:, y < Y]; b = np.argsort(-(s.mean(1) / s.std(1)))[:k]; q = np.flatnonzero(y == Y); a[q] = r[b][:, q].mean(0); a[q[0]] -= len(set(b) - old) / k * inv[b].mean() * cost * (1 if old else .5); old = set(b); info is not None and info.append(b)
    x = pd.Series(a, dd)[dd.year >= 2016]; x.attrs["inv"] = 0.; return x
def grid(**kw):
    R = []
    for f, w in itertools.product(FORMS, SM):
        o = top(smooth(form(f), w), L)
        for h, g in itertools.product(HOLD, GT): R.append(K.run(np.where((M["breadth"] >= .4)[:, None], o, -1) if g == "b40" else o, h, 1 / 20, start=2013, skip=True, **kw).to_numpy("float32"))
    return np.stack(R)
used = []; a = chain_(r1, info=used); K.show("chain, 15 versions", a); a.rename("ret").rename_axis("date").to_csv(ME / "returns_new_three_account.csv")
r2 = grid(cx=2.); K.show("same choices, 2x costs", chain_(r2, r1, cost=.032)); K.show("chosen and run at 2x costs", chain_(r2, cost=.032)); K.show("same choices, one day late", chain_(grid(delay=1), r1)); K.show("same choices, Rp 1 bn", chain_(grid(cap=1e9), r1))
al = [K.stat(chain_(r1, k=q))["cagr"] for q in (1, 3, 5, 10, 15, 20, 30, 64, 128)]; print("a year by number of versions kept 1 3 5 10 15 20 30 64 128:", np.round(al, 1))
vs = [V[b] for u in used for b in u]; from collections import Counter; print("chosen: gate", Counter(v[3] for v in vs), "hold", Counter(v[2] for v in vs), "smoothing", Counter(v[1] for v in vs), "form", Counter(v[0] for v in vs))
g = np.random.default_rng(7); U = []; strong = (M["c"] >= .8) & L
for n in range(40):                                                                                                       # random names keep their random rank for a month; gate 40%, held 20 or 40 by turns; half from the strongest fifth
    S = np.empty(L.shape, "float32")
    for m in np.unique(MO): d = MO == m; S[d] = g.random(N)
    s = K.stat(K.run(np.where((M["breadth"] >= .4)[:, None], top(np.where(strong if n % 4 < 2 else L, S, np.nan), L), -1), 20 if n % 2 else 40, 1 / 20, start=2016, skip=True)); U.append((n % 4 < 2, s["cagr"], s["sharpe"]))
U = pd.DataFrame(U, columns=["strong", "a", "s"]); print("random accounts under the same gate:", U.groupby("strong").agg(["mean", "max"]).round(2).to_string())
x = pd.Series(np.load(D / "X.npy"), days).pct_change().reindex(a.index); print("IHSG price a year", round(100 * ((1 + x).prod() ** (243 / len(x)) - 1), 1), "correlation", round(a.corr(x), 2), "beta", round(a.cov(x) / x.var(), 2))
b = pd.read_csv(ROOT / "scripts/research/round22/idx_dead/returns_vote_book_repaired.csv", index_col=0, parse_dates=True).iloc[:, 0].reindex(a.index).dropna(); q = a.reindex(b.index); K.show("Vote Book (repaired table), same days", b); K.show("new three, same days", q); K.show("half and half, equal risk", .5 * q / q.std() * b.std() + .5 * b); print("correlation with the Vote Book", round(q.corr(b), 2), "weekly", round(q.resample("W").sum().corr(b.resample("W").sum()), 2))
u = a.groupby(a.index.to_period("M")).sum(); print("months", len(u), "t", round(u.mean() / u.std() * len(u) ** .5, 1), "| 2026 by quarter", (100 * a["2026"].groupby(a["2026"].index.quarter).sum()).round(1).to_dict(), "| since 27 Nov 2026", round(100 * a["2026-11-27":].sum(), 1), "to", a.index[-1].date())
