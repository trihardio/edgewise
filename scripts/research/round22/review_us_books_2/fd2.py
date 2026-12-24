"""Claim 1 under attack."""
from base import *
z_ = np.load(H_ / "data/fd1.npz"); R = panel(); EE = {n: {k[4:]: z_[k] for k in z_.files if k.startswith(n + "_E_")} for n in "lr"}; LI = np.r_[0, np.cumsum(np.log1p(iwm))]; L = np.zeros((T + 1, N), "f4"); np.cumsum(np.log1p(np.maximum(R, -.999)), 0, out=L[1:]); m16 = yr >= 2016
def acc(E, keep, cost=1., oc=.001, hedge=True):
    M, I, _ = grid(R, E, keep, cost, oc); C = pick(M); r, v = chain(M, C), chain(I, C); return r, v, hedged(r, v)[0]
for n, nm in (("l", "live score"), ("r", "reviewer's score")):
    E = EE[n]; f3 = E["age"] < 3; print("==", nm); r0, v0, h0 = acc(E, None); r3, v3, h3 = acc(E, f3)
    ex = E["i"] + 21; q = E["ok"] & (E["sc"] > .97) & (E["mc"] >= 5e7) & (E["mc"] < 2e9) & (ex < T) & (yr[E["i"]] >= 2014); k = np.flatnonzero(q); i, j = E["i"][k], E["j"][k]; op = np.isfinite(E["eo"][k]); f = np.exp(L[i + 22, j] - L[i + 1, j]) * np.where(op, 1 / np.where(op, E["eo"][k], 1), 1) - np.exp(LI[i + 22] - LI[i + 1]) * np.where(op, 1 / iwo[i], 1); f = np.clip(f, -1, 1.5); st = ~f3[k]
    for a_, b_ in ((2014, 2019), (2020, 2022), (2023, 2026)):
        w = (yr[i] >= a_) & (yr[i] <= b_); X = np.c_[np.ones(w.sum()), st[w], E["sc"][k][w] > .99, np.log(E["mc"][k][w])]; be = np.linalg.lstsq(X, f[w], rcond=None)[0]; u_ = X * (f[w] - X @ be)[:, None]; g = pd.DataFrame(u_).groupby(i[w] // 5).sum().values; B = np.linalg.inv(X.T @ X); V = B @ (g.T @ g) @ B; print(f"  over .97, {a_}-{b_}: stale less fresh {100 * be[1]:+.1f} points in 21 sessions (t {be[1] / V[1, 1] ** .5:.1f}), stale {st[w].sum()} of {w.sum()}")
    M, *_ = acc(E, f3, 2.); show("  fresh 2x costs", M); show("  fresh 2x costs hedged", _[1]); r, v, h = acc(E, f3, oc=.004); show("  opening 40 bps worse, hedged", h)
    E2 = E | dict(eo=np.full(len(E["i"]), np.nan)); r, v, h = acc(E2, f3); show("  bought at the first close, hedged", h); r_, v_, h_ = acc(E2, None); diff("fresh less paper at the first close", h, h_)
    rng = np.random.default_rng(3); share = np.array([(~f3[q & (yr[E["i"]] == y)]).mean() if (q & (yr[E["i"]] == y)).any() else 0 for y in range(2026 + 1)]); sx, cg = [], []
    for _ in range(60): kp = rng.random(len(f3)) > share[yr[E["i"]]]; _r, _v, _h = acc(E, kp); s_ = stats(_h); sx.append(s_["sharpe"]); cg.append(s_["cagr"])
    s_ = stats(h3); print(f"  60 random lists of the same length, hedged: a year mean {np.mean(cg):.1f} best {np.max(cg):.1f} (real {s_['cagr']:.1f}); Sharpe mean {np.mean(sx):.2f} best {np.max(sx):.2f} (real {s_['sharpe']:.2f})")
    X = np.c_[np.ones(m16.sum()), iwm[m16], spy[m16]]
    for t_, x in (("plain", r3), ("hedged", h3)): y = (x - TB)[m16]; w, *_ = np.linalg.lstsq(X, y, rcond=None); e = y - X @ w; se = np.sqrt(np.diag(np.linalg.inv(X.T @ X)) * e.var()); print(f"  {t_}: beta IWM {w[1]:.2f} SPY {w[2]:.2f}, alpha {w[0] * 25200:.1f} a year (t {w[0] / se[0]:.1f}), invested {v3[m16].mean():.2f}")
    top = k[np.argsort(-f)][:20]; kp = f3.copy(); kp[top[:10]] = False; show("  without the ten best picks, hedged", acc(E, kp)[2]); kp[top] = False; show("  without the twenty best, hedged", acc(E, kp)[2]); w = i >= np.searchsorted(days, np.datetime64("2026-10-01")); print("  autumn 2026 picks", w.sum())
    lab = pd.read_csv(LAB / "returns_filing_drift_fresh_hedged.csv"); lr = pd.Series(lab.iloc[:, 1].values, pd.to_datetime(lab.iloc[:, 0])).reindex(pd.to_datetime(days)).fillna(0).values; show("  lab file", lr); hL = z_[n + "_hL"]; print("  corr", np.corrcoef(hL[m16], lr[m16])[0, 1].round(3))
    if n == "l": [pd.DataFrame(dict(date=days[m16], ret=z_[f"l_{a_}"][m16])).to_csv(H_ / f"returns_filing_drift_fresh{b_}_rebuilt.csv", index=False) for a_, b_ in (("hL", "_hedged"), ("rL", ""))]
