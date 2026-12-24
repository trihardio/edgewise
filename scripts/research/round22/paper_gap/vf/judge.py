"""The average of all 128 Venue Fade versions against the one version picked each January: difference by year, equal risk, luck, late fills, single events."""
import pickle
import numpy as np, pandas as pd
import veto as X
from veto import *
import late
from late import F
G = pickle.load(open(D / "grid.pkl", "rb")); R, two = G["A"][0], G["two"]; W = R["2022":]; rng = np.random.default_rng(3)
def pick1(R, n=1):
    out = []
    for y in range(2022, 2027):
        p = R[:str(y - 1)]; s = (p.mean() / p.std()).fillna(-9).sort_values(ascending=False, kind="stable"); out.append(R.loc[str(y), s.index[:n]].mean(axis=1))
    return pd.concat(out)
one, avg = pick1(R), W.mean(axis=1); f = lambda s: {k: round(float(v), 2) for k, v in st(s).items()}; Y = lambda s: {int(k): float(v) for k, v in yr(s).items()}
print("one version ", f(one), Y(one)); print("average     ", f(avg), Y(avg)); d = avg - one * avg.std() / one.std()
print("same daily swing: one version scaled to the average's risk", f(one * avg.std() / one.std()), Y(one * avg.std() / one.std()))
print("difference a year at equal risk", {int(y): round(100 * float(g.sum()), 1) for y, g in d.groupby(d.index.year)}, "t of the daily difference", round(float(d.mean() / d.std() * len(d) ** .5), 2))
z = pd.DataFrame([{"sh": st(pd.concat([W[W.columns[rng.integers(128)]][str(y)] for y in range(2022, 2027)]))["sh"], } for _ in range(2000)]); print("a version drawn blind each January: Sharpe quarters", z.sh.quantile([.05, .25, .5, .75, .95]).round(2).tolist(), "| the January choice", st(one)["sh"], "| the average", st(avg)["sh"], "beats", round(float((z.sh < st(avg)["sh"]).mean()), 3))
w = (1 + avg).groupby(pd.Grouper(freq="W")).prod() - 1; m = (1 + avg).groupby(pd.Grouper(freq="ME")).prod() - 1; a = avg[avg != 0]
print("green days", round(100 * float((a > 0).mean()), 1), "weeks", round(100 * float((w[w != 0] > 0).mean()), 1), "months", round(100 * float((m > 0).mean()), 1), "worst day", round(100 * float(avg.min()), 2), avg.idxmin().date(), "days with a position", round(float((avg != 0).mean()), 2))
print("twice the costs", f(two["2022":].mean(axis=1)))
# trades: one event is one bet, its result averaged over the versions that take it
T = pd.concat([X.book2(F, g[1], g[2], g[3], g[4], g[0])[1].assign(g=str(g)) for g in GRID]); T = T[T.t >= "2022"]; e = T.groupby(["t", "sym"]).agg(sum=("ret", "sum"), n=("ret", "size")); e["pnl"] = e["sum"] / 128 * 10; e["ret"] = e["sum"] / e.n
print("events", len(e), "days with events", e.reset_index().t.nunique(), "won", round(100 * float((e.ret > 0).mean()), 1), "mean result of a short", round(100 * float(e.ret.mean()), 2), "median", round(100 * float(e.ret.median()), 2), "mean in units of the 30% stop", round(float(e.ret.mean()) / .3, 3))
s = e.pnl.sort_values(); print("points of the account made by the best 5, 10, 20 events of", len(e), ":", [round(float(s.tail(k).sum()), 1) for k in (5, 10, 20)], "of", round(float(s.sum()), 1), "| worst", s.head(4).round(2).to_dict())
b = np.array([rng.choice(e.pnl.to_numpy(), len(e)).sum() for _ in range(5000)]) / 4.92; print("events drawn again: points a year, 5% / 50% / 95%", np.percentile(b, [5, 50, 95]).round(1).tolist())
by = e.groupby(e.index.get_level_values(0).year).pnl.agg(["size", "sum", "mean"]).round(2); print(by.to_string())
# late fills
fl = pd.read_parquet(D / "fills.parquet"); idx = [T0.searchsorted(t) for t in fl.t]; old = X.leg2; X.leg2 = late.leg_late
for q in ("m1", "m6", "m60"):
    late.NOW, late.MEAN = q, float(fl[q].mean()); late.SH = {(int(i), s): float(x) for i, s, x in zip(idx, fl.sym, fl[q])}
    Z = pd.DataFrame({g: X.book2(F, g[1], g[2], g[3], g[4], g[0])[0] for g in GRID})["2022":]; print("average, filled", q[1:], "minutes late", f(Z.mean(axis=1)), Y(Z.mean(axis=1)), flush=True)
    if q == "m1": Z.mean(axis=1).rename("ret").rename_axis("date").to_csv(env.HERE / "returns_venue_fade_average.csv") if "env" in globals() else Z.mean(axis=1).rename("ret").rename_axis("date").to_csv(D.parents[1] / "returns_venue_fade_average.csv")
X.leg2 = old
# without the Coinbase, Bithumb, Upbit events; first and second half
for v in "UBC":
    X.LEG.clear(); Z = pd.DataFrame({g: X.book2(F[F.ven != v], g[1], g[2], g[3], g[4], g[0])[0] for g in GRID})["2022":].mean(axis=1); print("without the events of", v, f(Z), Y(Z), flush=True)
