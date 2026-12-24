"""Big Money Lean with a cap on what one coin may earn or lose: rolling chain and average of 243, Binance + Gate as on paper."""
from p3lib import *
r, f, can = rl.returns(); days = rl.days; ix = days + pd.Timedelta(days=1); s0 = int(np.searchsorted(days, pd.Timestamp("2023-11-01"))); s1 = len(days) - 1
fb, fg = rl.facts("B", rl.M), rl.facts("G", rl.M); comb = {k: rl.rk(fb[k] + fg[k]) for k in fb}
W, R = both(comb, r, f, can, s0, s1, ix); one = {}
books(comb, r, f, can, s0, vers=[VERS[i] for i in (0, 100, 242)], each=lambda i, w: one.update({i: w.copy()}))
for i, k in enumerate((0, 100, 242)): print("parity with the reviewer's book", VERS[k], float(np.abs(rl.book(comb[VERS[k][0]], can, *VERS[k][1:], s0) - one[i]).max()))
np.savez_compressed(H / "data/p3_base.npz", avg=W["avg"], chain=W["chain"])
P = pd.DataFrame(rl.O).ffill(); g4 = np.log(P).diff(); v4 = (g4.rolling(180, min_periods=60).std() * 6 ** .5).to_numpy()
i = pd.Series(range(len(rl.grid)), rl.grid).reindex(days + pd.Timedelta(days=1)).to_numpy(); i = np.nan_to_num(i, nan=len(rl.grid) - 1).astype(int); vol = v4[i]   # known at 00:00, four hours before the fill
a0 = {"avg": s0, "chain": int(np.searchsorted(ix, pd.Timestamp("2024-07-01")))}
for nm, w in W.items():
    z = slice(a0[nm], s1); X = {"as is": w}
    for q in (.25, .5, .75): X[f"vol cap q{q}"] = cap_vol(w, vol, q)
    for lo, hi in ((.02, None), (.03, None), (.05, None), (None, .03), (None, .05), (.02, .02), (.03, .03), (.05, .05)):
        for win in (30, 90): X[f"pnl lo{lo} hi{hi} w{win}"] = cap_pnl(w, r, f, lo, hi, win)
    for k, y in X.items():
        x = pd.Series(rl.pnl(y, r, f, .0015)[0], ix)[z]; x2 = pd.Series(rl.pnl(y, r, f, .003)[0], ix)[z]
        c = lambda d: rl.stat(x[x.index < d])["cagr"]
        print(f"{nm:5s} {k:22s}", sm(x), "|2x", rl.stat(x2)["cagr"], "|no26", c("2026-01-01"), "|<Oct25", c("2025-10-01"), "|tops", tops(y[z], r[z], f[z]))
