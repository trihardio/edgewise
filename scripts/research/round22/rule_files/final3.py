"""The claim itself: ten equal slots, version chosen each 1 January from earlier years only (64 versions), 7 single accounts with a random
order of same-day signals. Saves the median account, then the same chain at 2 and 3 times the costs and one session late, and the floors one by one."""
import itertools

from final import Y, f, green
from idx_grid import *  # noqa: F403

if __name__ == "__main__":
    m = panel(); T = Table(m); g, X, a14, S = prepare(m); z = exit_lines(m); C = m["C"].to_numpy(float); Cf = m["C"].ffill(); hi = Cf.rolling(250, min_periods=250).max().to_numpy(float); r5 = (Cf / Cf.shift(5) - 1).to_numpy(float); trend = (z["ma50"] > z["ma200"]) & (C > z["ma50"]) & (r5 < .2)
    plain = dict(tstop=None, soft=None, be=None, parts=[], locks=[], trail=None, stp=None); names = list(itertools.product(["none", "notbear", "br40", "br50"], [1., 2., 3., 4.], [.9, .95], EXITS[2:4])); sh = lambda q: np.nan_to_num(q.mean(0) / np.where(q.std(0) > 0, q.std(0), np.inf) * 242 ** .5)
    kw = dict(slots=10, wmax=.1, risk=9.); sig = lambda n, d=0: dict(ent=np.roll(trend & (C >= n[2] * hi) & (S > n[1]) & g[n[0]][:, None], d, 0), xl=X[n[3]][0], sd=X[n[3]][1] * a14)
    TR = [trades(T, sig(n), plain, every=True) for n in names]; R = [np.array([account(T, t, seed=i, **kw).to_numpy() for t in TR]).T for i in range(7)]; dd = T.days[T.days >= "2010-01-01"]; yr = dd.year.to_numpy(); M = sum(R) / 7
    pk = {y: int(sh(M[yr < y]).argmax()) for y in range(2013, 2028)}; chain = lambda r: pd.Series(np.concatenate([r[yr == y, pk[y]] for y in range(2013, 2027)]), dd[yr >= 2013], name="ret")
    ch = [chain(r) for r in R]; o = np.argsort([f(s)["cagr"] for s in ch]); s = ch[o[3]]; print("ten slots, rolling:", sorted(f(q)["cagr"] for q in ch), "median", f(s), Y(s), "green", green(s), "| without its best year", f(s[s.index.year != 2021]), "| without 2025", f(s[s.index.year != 2025]), "| versions", {y: names[p] for y, p in pk.items()}, flush=True)
    s.rename_axis("date").to_csv(HERE / "returns_year_high_leaders.csv")
    for nm, co, d in (("2x costs", 2., 0), ("3x costs", 3., 0), ("one session late", 1., 1)):
        U = {p: trades(T, sig(names[p], d), plain, every=True, cost=co) for p in set(pk[y] for y in range(2013, 2027))}; r = []
        for i in range(5): a = {p: account(T, t, seed=i, **kw).to_numpy() for p, t in U.items()}; r.append(pd.Series(np.concatenate([a[pk[y]][yr == y] for y in range(2013, 2027)]), dd[yr >= 2013]))
        q = r[np.argsort([f(x)["cagr"] for x in r])[2]]; print(nm, sorted(f(x)["cagr"] for x in r), "median", f(q), "without best year", f(q[q.index.year != max(years(q), key=years(q).get)]), flush=True)
    A = pd.DataFrame(M, dd); L = pd.DataFrame([(*n, *f(A[k]["2013":]).values()) for k, n in enumerate(names)], columns=["gate", "floor", "near", "exit", "cagr", "sharpe", "fall"]); print(L.groupby("floor")[["cagr", "sharpe", "fall"]].agg(["min", "median", "max"]).round(1).to_string()); print(L.groupby("gate")[["cagr", "sharpe", "fall"]].median().round(2).to_string()); print("done")
