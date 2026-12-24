"""Yearly choice of lam, smoothing, band and mode redone on the reviewer's account, each setting judged by the average of four slightly jittered paths. For the lab's sets (past-only scale) and for the reviewer's own sets."""
from attack2 import *
def go(name, get, save=None):
    g = np.random.default_rng(11); J = [(1 + g.uniform(-.01, .01, (G, N))).astype(np.float32) for _ in range(4)]; res, two = {}, {}
    for lam in (.2, .5, 1.):
        x = get(lam)
        for sm in (0, 24, 72):
            z = shape(x, sm)
            for bd in (.001, .003, .006, .01, .015):
                for e in (0, 1):
                    k = (lam, sm, bd, e); r = [account(z * j, bd, e) for j in J]; res[k] = r; two[k] = [account(z * J[0], bd, e, mult=2.)]
    f = lambda d: d.mean() / d.std(); ch = {y: max(res, key=lambda k: np.mean([f(d["2021":str(y - 1)]) for d in res[k]])) for y in range(2022, 2027)}; print(name, ch)
    runs = [pd.concat([res[ch[y]][i][str(y)] for y in ch]) for i in range(4)]; s = [stats(d) for d in runs]; show(name + " chain", s); show(name + " chain 2x cost", [stats(pd.concat([two[ch[y]][0][str(y)] for y in ch]))])
    q = [np.mean([stats(d)["sh"] for d in r]) for r in res.values()]; print("  every setting, Sharpe min/median/max", np.round([min(q), np.median(q), max(q)], 2)); m = sorted(range(4), key=lambda i: s[i]["cagr"])[1]
    if save: runs[m].rename("ret").rename_axis("date").to_csv(D / save); print("  saved run", s[m], "without 2026", stats(runs[m], b="2025-12-31")["cagr"])
    return runs[m]
if __name__ == "__main__":
    a = go("lab sets", lambda l: sum(norm(labsum([b], (.2, .5, 1.).index(l))[0]) for b in SIX) / 6, "chain_lab.csv"); b = go("own sets", lambda l: np.load(D / f"six_{l}.npy"), "chain_own.csv"); print("correlation of the two", round(pd.concat([a, b], axis=1).corr().iloc[0, 1], 2))
    dec = pd.read_csv(D / "december.csv", index_col=0, parse_dates=True).ret; dec.index = pd.DatetimeIndex(pd.to_datetime(dec.index, utc=True)); full = pd.concat([a, dec]); full.index = full.index.strftime("%Y-%m-%d"); full.rename("ret").rename_axis("date").to_csv(ME / "returns_six_corrected.csv"); print("with December", {k: v for k, v in stats(pd.concat([a, dec]), b="2026-12-21").items()})
