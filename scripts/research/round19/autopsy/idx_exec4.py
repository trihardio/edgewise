"""Same as idx_exec3, honest at the limits: no same-close buy when the stock closed on its high up 9%+, no same-close sale when it closed on its low
down 6%+ (both wait for the open as before). Plus: only a share of orders fill in the post-closing session, the rest wait for the open."""
from idx_exec2 import *
r1 = C / np.vstack([C[:1], C[:-1]]) - 1; hi, lo = P["H"], P["L"]
up = np.roll((C >= hi * .9999) & (r1 > .09), 1, 0); dn = np.roll((C <= lo * 1.0001) & (r1 < -.06), 1, 0)
print("share of same-close sales blocked is judged on all cells:", np.nanmean(dn).round(4), np.nanmean(up).round(4))
B0, S0 = np.where(up, O, pc), np.where(dn, O, pc); rows = []
def go(B, S_, N, tm, kq, k=1.):
    Q = dict(P); Q["OS"] = O; Q["O"] = B; Q["SX"] = S_
    return sim2(Q, F, UP & (K >= kq) & g[:, None] & (r5 < .2), a, b, key=K, N=N, eq_w=True, wmax=1 / N, T=None, entry="open", gate=g, st=5., tm=tm, k=k)[0].pct_change().fillna(0)["2015":]
rng = np.random.default_rng(1); part = rng.random(O.shape) < .5
for N in (5, 10, 20):
    for tm in (2.5, 3.):
        for kq in (.8, .9):
            base = go(O, O, N, tm, kq)
            for n, (B, S_) in dict(both=(B0, S0), sell=(O, S0), buy=(B0, O), half=(np.where(part, B0, O), np.where(part[::-1], S0, O))).items():
                r = go(B, S_, N, tm, kq); w = (np.log1p(r) - np.log1p(base)); y = (w.groupby(w.index.year).sum() * 100); w = w.resample("ME").sum()
                rows.append(dict(N=N, tm=tm, kq=kq, v=n, base=met(base)[0], new=met(r)[0], shb=met(base)[1], shn=met(r)[1], t=w.mean() / w.std() * len(w) ** .5, up=int((y > 0).sum()), y=y.round(1).tolist()))
t = pd.DataFrame(rows); t.to_csv(H / "data/idx_exec4.csv", index=False)
print(t.groupby("v")[["base", "new", "shb", "shn", "t", "up"]].mean().round(2)); print({v: np.mean(x.y.tolist(), 0).round(1).tolist() for v, x in t.groupby("v")}); print("versions better", t.assign(b=t.new > t.base).groupby("v").b.sum().to_dict())
