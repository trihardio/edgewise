"""Rolling proof. Each January score every version on earlier years only, run the best k side by side for the next year, chain the years. -> data/chain_<name>.npz"""
from sim import *
def load():
    a = np.load(D / "grid.npz"); X, nm = [a["X"]], ["g|" + str(n) for n in a["nm"]]
    for h in (63, 21, 5): b = np.load(D / f"strong_{h}.npz"); X.append(b["X"]); nm += ["s|" + str(n) for n in b["nm"]]
    return np.vstack(X), np.array(nm)
def score(X, a, b, how):
    x = X[:, a:b] - bil[a:b]; y = qqq[a:b] - bil[a:b]
    if how == "sharpe": return x.mean(1) / x.std(1)
    be = ((x - x.mean(1, keepdims=True)) * (y - y.mean())).mean(1) / y.var(); e = x - be[:, None] * y
    if how == "ir": return e.mean(1) / e.std(1)
    if how == "alpha": return e.mean(1)
    if how == "cagr": return np.log1p(X[:, a:b]).mean(1)
def chain(X, nm, first, k, how, s0, back=None, verbose=False, group=None):
    out = np.zeros(T); picks = {}
    for y in range(first, 2027):
        b = np.searchsorted(yr, y); a = np.searchsorted(yr, max(s0, y - back) if back else s0); sc = score(X, a, b, how); o = np.argsort(-sc)
        if group is not None:          # at most one version of a family, so that the k are not twins
            seen, p = set(), []
            for i in o:
                if group[i] not in seen: seen.add(group[i]); p.append(i)
                if len(p) == k: break
            o = np.array(p)
        p = o[:k]; e = np.searchsorted(yr, y + 1); out[b:e] = (np.cumprod(1 + X[p, b:e], 1).mean(0) / np.r_[1, np.cumprod(1 + X[p, b:e], 1).mean(0)[:-1]] - 1); picks[y] = [str(nm[i]) for i in p]
    return out, picks
if __name__ == "__main__":
    X, nm = load(); rnd = np.array(["random" in n for n in nm]); U = ~rnd; print(X.shape, "versions, random ones left out:", rnd.sum()); Xs, ns = X[U], nm[U]; fam = np.array(["|".join(n.split("|")[:2]) for n in ns])
    show("QQQ 2016", qqq, a=2016); show("SPY 2016", spy, a=2016)
    g = np.array([n.startswith("g|") for n in ns]); st = ~g; wd = np.array([n.startswith("g|wide|") for n in ns])
    for lab, m, s0 in (("all", np.ones(len(ns), bool), 2013), ("strength only", st, 2011), ("grid only", g, 2013), ("wide only", wd, 2013)):
        for how in ("sharpe", "ir", "alpha"):
            for k in (5, 20):
                r, p = chain(Xs[m], ns[m], 2016, k, how, s0); show(f"{lab} {how} k{k}", r, a=2016)
        r, p = chain(Xs[m], ns[m], 2016, 5, "sharpe", s0, group=fam[m]); show(f"{lab} sharpe k5 families", r, a=2016); print("   ", {y: v[:2] for y, v in p.items() if y in (2016, 2020, 2026)})
    log("rolling choice", 28, "4 pools x 3 yardsticks x 5 or 20 versions, and one a family", "see NOTES")
