"""Signals built from raw facts inside any universe, and the ways to turn them into a held book."""
from lib import *

KEEP = ["tk1", "tk3", "tk7", "tk14", "tk28", "fu1", "fu3", "fu7", "fu14", "pr1", "pr7", "flow_oi7", "flow_oi28",
        "ls7", "ls_chg", "oi7", "oi30", "tta7"]
GRP = {"flow7": [("tk7", 1)], "flowM": [("tk3", 1), ("tk7", 1), ("tk14", 1), ("tk28", 1)],
       "carry3": [("fu3", -1)], "carryM": [("fu1", -1), ("fu3", -1), ("fu7", -1), ("fu14", -1)],
       "flowOI": [("flow_oi7", 1), ("flow_oi28", 1)],
       "crowd": [("ls7", -1), ("ls_chg", -1), ("oi7", -1), ("oi30", -1), ("tta7", -1)], "retail": [("ls7", -1), ("ls_chg", -1)]}


def raw(P):
    p = HERE / "data/raw.npz"
    if not p.exists():
        import feats
        F = feats.facts(P)
        np.savez(p, **{k: F[k].to_numpy(np.float32) for k in KEEP})
    z = np.load(p)
    return {k: z[k][:len(P.idx)] for k in KEEP}


def rk(x):
    return pd.DataFrame(x).rank(axis=1, pct=True).to_numpy() - .5


class Sig:
    def __init__(self, P):
        self.P, self.R, self.c = P, raw(P), {}

    def __call__(self, groups, top, min_qv=2e6, wts=None):
        """Sum over groups of the group's re-ranked mean rank. A group with no data for a coin counts as neutral, except flow."""
        U = self.P.uni(top, min_qv).to_numpy() & ~np.isnan(self.R["tk7"])
        S = np.zeros(U.shape)
        for i, g in enumerate(groups):
            key = (g, top, min_qv)
            if key not in self.c:
                rs = [sg * rk(np.where(U, self.R[f], np.nan)) for f, sg in GRP[g]]
                self.c[key] = np.nan_to_num(rk(np.nanmean(rs, axis=0) if len(rs) > 1 else rs[0])).astype(np.float32)
            S += (1 if wts is None else wts[i]) * self.c[key]
        return pd.DataFrame(np.where(U, S, np.nan), self.P.idx, self.P.cols)


def sticky(P, S, q=.2, out=.35, iv=True, slow=5):
    """Enter at the top/bottom q, leave only when the rank falls past `out`; then smooth the weights over `slow` days."""
    r = S.rank(axis=1, pct=True).to_numpy()
    st = np.zeros(r.shape, np.int8)
    p = np.zeros(r.shape[1], np.int8)
    for t in range(len(r)):
        x = r[t]
        p = np.where(x > 1 - q, 1, np.where(x <= q, -1, np.where((p == 1) & (x > 1 - out), 1, np.where((p == -1) & (x <= out), -1, 0)))).astype(np.int8)
        st[t] = p
    w = (1 / P.vol.clip(lower=.01)).to_numpy() if iv else np.ones(r.shape)
    w = np.nan_to_num(w)
    L, K = w * (st == 1), w * (st == -1)
    with np.errstate(all="ignore"):
        T = np.nan_to_num(.5 * L / L.sum(1, keepdims=True)) - np.nan_to_num(.5 * K / K.sum(1, keepdims=True))
    T[(~np.isnan(r)).sum(1) < 15] = 0
    return pd.DataFrame(T, S.index, S.columns).ewm(span=slow, adjust=False).mean() if slow > 1 else pd.DataFrame(T, S.index, S.columns)


g = lambda x: x.mean() / x.std() * 365**.5  # noqa: E731


def rep(P, nm, T, log, show=True, **kw):
    x, tu = pnl(P, T, parts=True)
    x2, xm = pnl(P, T, 2), pnl_maker(P, T)
    s = stat(x["2022":])
    if show:
        print(f"{nm:32} 20-21 {g(x['2020-09':'2021']):4.2f} 22-23 {g(x['2022':'2023']):4.2f} 24-26 {g(x['2024':]):4.2f} | 22-26 {g(x['2022':]):4.2f} mk {g(xm['2022':]):4.2f} 2x {g(x2['2022':]):4.2f} cagr {s['cagr']:4.1f} dd {s['dd']:4.1f} v {s['vol']:4.1f} to {tu['2022':].mean():.3f} | {years(x['2022':])}", flush=True)
    csv.writer(open(HERE / "trials.csv", "a", newline="")).writerow([log, nm, "2022", "2026", *(round(s[k], 3) for k in ("sr", "cagr", "dd", "vol")), years(x)])
    return x, xm


def exante_vol(P, X, win=60):
    """Yearly volatility of today's targets over the last `win` closed days."""
    W, c, v = X.to_numpy(), P.c.pct_change(fill_method=None).fillna(0).to_numpy(), np.zeros(len(X))
    for t in range(win, len(W)):
        ix = np.nonzero(W[t])[0]
        if len(ix):
            v[t] = (c[t - win + 1:t + 1][:, ix] @ W[t, ix]).std() * 365**.5
    return pd.Series(v, P.idx)


def vol_target(P, X, tv=.15, cap=3.):
    """cap: most the target book may be scaled up. The scale is smoothed over 5 days."""
    return X.mul((tv / exante_vol(P, X).clip(lower=.05)).clip(upper=cap).ewm(span=5).mean(), axis=0)


def band(P, X, b=.0015):
    """Trade a coin only when it is more than b of the account away from its target (or must be closed)."""
    W, net, r = X.shift(1).fillna(0).to_numpy(), P.net.to_numpy(), P.ret.fillna(0).to_numpy()
    out, h = np.zeros(W.shape), np.zeros(W.shape[1])
    alive = P.o.notna().to_numpy()
    for t in range(len(W)):
        go = (np.abs(W[t] - h) > b) | ((np.abs(W[t]) < 1e-9) & (h != 0)) | ~alive[t]
        h = np.where(go, W[t], h)
        out[t] = h
        h = h * (1 + r[t]) / (1 + (h * net[t]).sum())
    return pd.DataFrame(out, X.index, X.columns).shift(-1).fillna(0)
