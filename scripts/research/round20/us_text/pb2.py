"""Where does the short leg's paper edge go? costs, borrow, the wider band, the fee filter, beta."""
from pbook import *
g = pd.read_parquet(W / "grid.parquet"); s = np.load(W / "s_cat_1.npy"); FE = feemat(); fee = FE[g.t.values, g.j.values]; IW = B["IWM"]
def beta_hedge(o, side):
    r = pd.Series(o["ret"]); i = pd.Series(IW[o["t"]]); u = r + side * i * o["gross"]  # take the 1x hedge back out: leg alone
    b = (u.rolling(120, min_periods=60).cov(i) / i.rolling(120, min_periods=60).var()).shift(1).fillna(side); return (u - b * i).values, b
G_ = B["G"][:, 1:].mean(1)
for lab, sh, bd, ok, kw in (("free 10/10 all fees", .1, .1, None, dict(cost=0, borrow=0)), ("free 10/20 all fees", .1, .2, None, dict(cost=0, borrow=0)), ("free 10/20 fee<10%", .1, .2, fee < .1, dict(cost=0, borrow=0)), ("paid 10/10 all fees", .1, .1, None, {}), ("paid 10/20 fee<10%", .1, .2, fee < .1, {}), ("paid 3/8 fee<10%", .03, .08, fee < .1, {})):
    S = run(lists(g, s, sh, bd, -1, ok=ok), -1, cap=.05, fee=FE, **kw); r, b = beta_hedge(S, -1); print(f"{lab:20s} names {S['n'].mean():.0f} borrow {S['borrow'].mean() * 25200:.1f}% beta {b.iloc[-2000:].mean():.2f}"); print("   ", stats(S["ret"], S["t"], "1x IWM")[0]); print("   ", stats(r, S["t"], "beta hedge")[0], flush=True)
