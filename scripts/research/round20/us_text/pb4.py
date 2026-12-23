"""When does shorting the worst filers pay? Split the daily book by facts known the evening before."""
from pbook import *
g = pd.read_parquet(W / "grid.parquet"); FE = feemat(); fee = FE[g.t.values, g.j.values]; s = np.load(W / "s_cat_1.npy")
S = run(lists(g, s, .01, .02, -1, ok=fee < .2), -1, cap=.05, fee=FE); r, t = S["ret"], S["t"]; np.savez(W / "short1.npz", r=r, t=t, gross=S["gross"]); eq = np.r_[0, np.cumsum(np.log1p(r))]; I = CI; n = len(r)
F_ = {f"own trend {h}d up": np.array([eq[i] > eq[max(0, i - h)] if i > 20 else True for i in range(n)]) for h in (21, 63, 126, 252)}
F_ |= {f"IWM up {h}d": I[t] > I[t - h] for h in (21, 63, 126, 252)}
v = pd.Series(r).rolling(21).std().shift(1); F_["own vol high"] = (v > v.rolling(504, min_periods=100).median()).values
gg = CG[:, 1]; F_ |= {f"small v big up {h}d": (gg[t] - gg[t - h]) > (CP[t] - CP[t - h]) for h in (21, 63, 126)}
for k, m in F_.items(): a, b = r[m], r[~m]; print(f"{k:22s} on {m.mean():.2f}: {a.mean() * 25200:6.1f}%/y sh {a.mean() / a.std() * 252 ** .5:5.2f} | off {b.mean() * 25200:6.1f}%/y sh {b.mean() / b.std() * 252 ** .5:5.2f}")
