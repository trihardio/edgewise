"""What the vanished names do to round 22's claim itself (Opening Auction Pairs, all 18 versions of 5, 7, 10 a side), same models, same draws; standard costs without the 35-cent minimum. And safer honest forms: $100m+ or $10+ names with the 4% cap."""
import auc5; from auc5 import *
import auc2
N, V = pd.read_parquet(D / "auc_picks.parquet"), pd.read_parquet(D / "dead_picks.parquet"); days = ALL[ALL >= "2015"]
def chain(P_, src):
    x = P_[P_.src == src]; T, T2 = {}, {}
    for M in (5, 7, 10):
        for g in (-1e9, 0, 10, 20, 30, 40): w = np.where((x.rk <= M) & (x.side * x.x0 > g), 1 / (2 * M), 0.); T[M, g], T2[M, g] = (account(x, w, ALL, 1e7, m).ret for m in (1., 2.))
    pk = {y: max(T, key=lambda k: sh(T[k][:str(y - 1)])) for y in range(2015, 2027)}; return [pd.concat([t[pk[y]][str(y)] for y in pk]) for t in (T, T2)]
for nm, P_ in (("today's Nasdaq list, as claimed", N), ("vanished names in", V)):
    z = [chain(P_, f"own{i}") for i in range(5)]; print(nm, "| draw 2", st(z[2][0]), "| five draws a year", round(np.mean([100 * ((1 + a).prod() ** (252 / len(a)) - 1) for a, _ in z]), 1), "Sharpe", round(np.mean([sh(a) for a, _ in z]), 2), "2x", round(np.mean([100 * ((1 + b).prod() ** (252 / len(b)) - 1) for _, b in z]), 1), round(np.mean([sh(b) for _, b in z]), 2), "worst day", round(100 * min(a.min() for a, _ in z), 1), "fall", round(np.mean([100 * ((1 + a).cumprod() / (1 + a).cumprod().cummax() - 1).min() for a, _ in z]), 0), "|", yrs(z[2][0]))
X = pd.read_parquet(D / "roll_dead.parquet"); X = X[X.w >= 1000 / 37_000]
for nm, f in (("all, cap 4%", X.w > 0), ("$100m+, cap 4%", X.adv >= 1e8), ("$10+, cap 4%", X.raw >= 10), ("$100m+ and $10+, cap 4%", (X.adv >= 1e8) & (X.raw >= 10))):
    q = [[account(x, x.w.clip(upper=.04).to_numpy(), days, 37_000., m).ret for m in (1., 2.)] for x in (X[f & (X.src == f"own{i}")] for i in range(5))]; print(nm, "Sharpe", round(np.mean([sh(a) for a, _ in q]), 2), "2x", round(np.mean([sh(b) for _, b in q]), 2), "since 2022", round(np.mean([sh(a["2022":]) for a, _ in q]), 2), round(np.mean([sh(b["2022":]) for _, b in q]), 2), "a year", round(np.mean([a.mean() * 25200 for a, _ in q]), 1), "2015-21", round(np.mean([sh(a[:"2021"]) for a, _ in q]), 2))
