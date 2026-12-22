"""Rank vaults on their stored past, invest, hold, re-rank. Fee: the leader keeps 10% of every winning hold (HLP charges none)."""
from vaults import *
def feats(V, now, mine):
    """One row a vault at time `now`, from points stored by then."""
    rows = []
    for i, v in enumerate(V):
        k = np.searchsorted(v["t"], now, "right") - 1
        if k < 3 or now - v["t"][k] > 40 * DAY: continue
        t, r, li, e = v["t"][:k + 1], v["r"][:k], v["li"][:k + 1], v["e"][:k + 1]; age = (now - t[0]) / DAY
        if e[-1] < mine or age < 45: continue
        at = lambda d: np.interp(now - d * DAY, t, li)
        dt = np.diff(t) / DAY; act = dt > 0; m = np.log1p(np.clip(r[act], -.99, None)) / dt[act]; mu = li[-1] / age; sd = np.sqrt(np.average((m - mu) ** 2, weights=dt[act]) * np.median(dt[act])) + 1e-3
        cum = li - np.maximum.accumulate(li)
        rows.append((i, age, e[-1], li[-1] - at(30), li[-1] - at(90), li[-1], mu * 365 ** .5 / sd * 1, 1 - np.exp(cum.min()), 1 - np.exp(cum[-1]), v.get("nf", 0)))
    return pd.DataFrame(rows, columns=["i", "age", "usd", "r30", "r90", "rall", "sr", "mdd", "dd", "nf"]).set_index("i")
SCORES = {"sharpe": lambda f: f.sr, "r90": lambda f: f.r90, "r30": lambda f: f.r30, "rall": lambda f: f.rall / f.age, "calmar": lambda f: f.rall / f.age / (f.mdd + .05), "oldest": lambda f: f.age, "biggest": lambda f: f.usd,
          "sharpe_old": lambda f: f.sr.where(f.age > 180), "calm_up": lambda f: f.sr.where((f.mdd < .15) & (f.r30 > 0) & (f.age > 90)), "all": lambda f: f.usd * 0 + np.random.default_rng(0).random(len(f)), "worst30": lambda f: -f.r30}
def run(V, I, score, top=10, mine=5e4, hold=4, fee=.1, seed=None):
    """Weekly tranches would hide nothing here, so one book re-ranked every `hold` weeks, averaged over the `hold` starting weeks. Returns weekly series."""
    out = []
    for s0 in range(hold):
        R = pd.Series(0., GRID[1:]); N = R.copy()
        for g in range(s0, len(G) - 1, hold):
            f = FE[g, mine] if (g, mine) in FE else FE.setdefault((g, mine), feats(V, G[g], mine))
            if len(f) < 8: continue
            s = score(f).dropna(); pick = s.nlargest(top).index
            if not len(pick): continue
            e = min(g + hold, len(G) - 1); w = np.exp(I[pick, g:e + 1] - I[pick, g][:, None]); w = np.nan_to_num(w, nan=1.)
            w[:, -1] -= fee * np.clip(w[:, -1] - 1, 0, None); b = w.sum(0) / max(top, 1) + (1 - len(pick) / top); R.iloc[g:e] = b[1:] / b[:-1] - 1; N.iloc[g:e] = len(pick)
        out.append(R)
    return sum(out) / len(out)
FE = {}
def stat(r):
    r = r[r.ne(0).cumsum() > 0]; eq = (1 + r).cumprod(); g = r.groupby(r.index.year)
    return f"cagr {eq.iloc[-1] ** (52.18 / len(r)) - 1:7.1%} sh {r.mean() / (r.std() + 1e-9) * 52.18 ** .5:5.2f} dd {(1 - eq / eq.cummax()).max():5.1%} | " + " ".join(f"{y}:{((1 + x).prod() - 1) * 100:.0f}" for y, x in g)
if __name__ == "__main__":
    V = load(); I, J, E, K, L = grid(V); print(len(V), "vaults; investable (>=$50k) by date", [(str(GRID[g].date()), len(FE.setdefault((g, 5e4), feats(V, G[g], 5e4)))) for g in range(10, len(G), 26)])
    for mine in (2e4, 1e5):
        for top in (10,):
            for k, s in SCORES.items(): print(f"min ${mine / 1e3:.0f}k top{top} {k:10s}", stat(run(V, I, s, top, mine)), "| harsh", stat(run(V, J, s, top, mine)).split("|")[0])
