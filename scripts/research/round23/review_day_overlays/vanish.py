"""Names that are gone today: how complete the table is, what picks in dying names earned, one pooled universe in place of two halves, days without the best ones, and results by year."""
from attack import *
import attack, book
cal = pd.read_parquet(H / "data/picks.parquet", columns=["d"]).d.drop_duplicates().sort_values(); days = pd.DatetimeIndex(cal); d15 = days[days >= "2015"]
L = pd.read_parquet(H.parents[1] / "round22/review_ndx_stocks_in_play/data/p.parquet", columns=["sym", "d"]).groupby("sym").d.max()
X = {i: pd.read_parquet(H / f"data/w_{i}.parquet") for i in range(5)}; x = pd.concat([X[i].assign(i=i) for i in X]); x = x[x.w >= .027].copy(); x["yr"] = x.d.dt.year; x["left"] = (x.sym.astype(str).map(L) - x.d).dt.days; x["dying"] = x.gone & (x.left <= 365)
e = 1e4 * (x.gs - LOSS * x.atr - .0010); print("picks that vanish within a year, % by year", (100 * x.dying.groupby(x.yr).mean()).round(1).to_dict())
for n, k in (("dying long", x.dying & (x.side > 0)), ("dying short", x.dying & (x.side < 0)), ("other long", ~x.dying & (x.side > 0)), ("other short", ~x.dying & (x.side < 0))): print(n, int(k.sum() / 5), "picks a draw, net bps", round(e[k].mean(), 1), "since 2021", round(e[k & (x.yr >= 2021)].mean(), 1))
def pooled(i, K=20):
    p = picks(i); p = p[p.half == "all"].copy(); T_ = table(p, days, 1.5); out = []
    for y in range(2015, 2027):
        top = T_[T_.index.year < y].apply(sr).nlargest(K).index; z = p[p.d.dt.year == y]
        for v in top: m = mask(z, VERS[v]); out.append(z.loc[m, ["d", "sym", "side"]].assign(w=1 / VERS[v][1] / K))          # one universe, twice the size, the same money as two halves
    w = pd.concat(out).groupby(["d", "sym", "side"], observed=True).w.sum().reset_index(); return w.merge(p.drop_duplicates(["d", "sym", "side"]), on=["d", "sym", "side"], suffixes=("", "_"))
P = [pooled(i) for i in range(5)]
for n, k in (("one pooled universe", {}), ("the same at 2x costs", dict(mult=2.)), ("the same, floor 1.35%", dict(floor=.0135))): print(lines(n, [acct(p, d15, **k) for p in P]), flush=True)
stat(acct(P[0], d15), "pooled draw 0"); A = [acct(X[i], d15, hedge_min=True) for i in range(5)]
print(lines("without the best 20 days", [a.sort_values()[:-20].sort_index() for a in A])); print(lines("last 250 sessions", [a[-250:] for a in A])); print(lines("without 2024 and 2025", [a[~a.index.year.isin([2024, 2025])] for a in A])); print(lines("2015 to 2021", [a[:"2021"] for a in A]))
print("mean of draws by year", {y: round(100 * np.mean([(1 + a[a.index.year == y]).prod() - 1 for a in A]), 1) for y in range(2015, 2027)}); m = int(np.argmin([abs(sr(a) - np.mean([sr(b) for b in A])) for a in A])); print("draw nearest the mean", m); stat(A[m], "corrected file"); stat(acct(X[m], d15, mult=2., hedge_min=True), "2x")
for i, a in enumerate(A): a.rename("ret").rename_axis("date").to_csv(H / f"data/picks_{i}_1x.csv"); acct(X[i], d15, mult=2., hedge_min=True).rename("ret").rename_axis("date").to_csv(H / f"data/picks_{i}_2x.csv")
A[m].rename("ret").rename_axis("date").to_csv(H / "returns_day_picks_corrected.csv")
