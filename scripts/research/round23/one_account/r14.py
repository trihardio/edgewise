"""14. Does halving after a fall cost money on real books? Every paper account with four years of days, its whole history, fall measured in its own yearly swings as for the account (15% fall at 11% swing = 1.36 swings, back at 0.73). Timing gain = what the cut earned against the same average size held all the time. Then 300 random six-book accounts, 2016 on."""
from r7 import *
def cut(r, v, hi=1.36, lo=.73, size=.5):
    w = pk = 1.; s = 1.; z = np.empty(len(r))
    for i, x in enumerate(r):
        z[i] = s; w *= 1 + s * x; pk = max(pk, w); d = 1 - w / pk; s = size if d > hi * v else 1. if d < lo * v else s
    return z
def one(r):
    r = r.dropna(); v = r.std() * 365 ** .5; z = cut(r.to_numpy(), min(v, .6)); g = 36500 * float((r * z).mean() - r.mean() * z.mean()); m = lambda a: float((1 - (1 + a).cumprod() / (1 + a).cumprod().cummax()).max()) * 100; return dict(days=len(r), swing=round(100 * v, 1), fired=round(100 * float((z < 1).mean()), 1), timing=round(g, 2), per_swing=round(g / v / 100, 3), fall=round(m(r), 1), fall_cut=round(m(r * z), 1), fall_const=round(m(r * z.mean()), 1))
t = pd.DataFrame({k: one(X[k][:"2026-11-30"]) for k in X if X[k].notna().sum() >= 1460}).T; f = t[t.fired > 0]; first = f.groupby(cl.reindex(f.index)).per_swing.mean(); print(len(t), "books,", len(f), "with a cut; timing gain per yearly swing: mean", round(f.per_swing.mean(), 3), "by cluster", round(first.mean(), 3), "t", round(first.mean() / first.std() * len(first) ** .5, 1), "| losers", int((f.per_swing < 0).sum()), "| fall: plain", round(f.fall.mean(), 1), "cut", round(f.fall_cut.mean(), 1), "constant size", round(f.fall_const.mean(), 1)); t.to_csv(H / "cut_on_books.csv")
print(t.loc[[k for k in t.index if k in s6]].to_string())
rng = np.random.default_rng(3); long = [k for k in X if X[k]["2016":].notna().sum() >= 1460]; o = []
for i in range(300): p = rng.choice(long, 6, replace=False); q = X.loc["2016":"2026-11-30", p]; q = q / q.std(); q = q.mean(axis=1).fillna(0); q = q - q.mean() + .5 * q.std() / 365 ** .5 * 1.; o.append(one(q * .11 / 365 ** .5 / q.std()))
o = pd.DataFrame(o); print("random six-book accounts at 11% swing, Sharpe set to 0.5:", o[["fired", "timing", "fall", "fall_cut", "fall_const"]].mean().round(2).to_dict(), "| timing below zero in", int((o.timing < 0).sum()), "of", len(o))
