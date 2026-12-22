"""Corrected chain: my forecasts, repaired splits and all funds, spread by the lab-style signed 250-day mean, plus stress runs."""
from sim import *
import sys
d = load(); q = pd.read_pickle(H / "data" / "pred.pkl"); P, r, mine, disc, elig = q["P"], q["r"], q["cost"], q["disc"], q["elig"]
h, l, lc = np.log(d["high"]), np.log(d["low"]), np.log(d["close"]); eta = (h + l) / 2
s2 = (4 * (lc - eta) * (lc - eta.shift(-1))).shift(1).rolling(250, min_periods=60).mean()
cost = .0005 + np.maximum(np.sqrt(s2.clip(lower=0)), .01 / d["close"]).clip(upper=.02) / 2
def chain(P, **k):
    A = pd.DataFrame({(f, K, m): sim(P[f], r, cost, K, m, **k) for f in P for K in (5, 10, 20) for m in (1, 1.5, 2, 3)})
    out, pk = [], {}
    for y in range(2006, 2028):
        a = A[A.index.year < y]; b = (a.mean() / a.std()).idxmax(); pk[y] = (b[0], int(b[1]), float(b[2])); out.append(A[b][A.index.year == y])
    return pd.concat(out), pk, A
def show(n, s): print(f"{n:42}", {k: float(v) for k, v in stats(s["2006":]).items()}, "2016 on", float(stats(s["2016":])["cagr"]), "2023 on", float(stats(s["2023":])["cagr"]), flush=True)
if __name__ == "__main__":
    s, pk, A = chain(P); show("corrected chain", s); print(pk); print(((1 + s).groupby(s.index.year).prod() - 1).mul(100).round(1).to_dict())
    s.rename("ret").rename_axis("date").to_csv(H / "returns_discount_snapback_corrected.csv"); pd.to_pickle(A, H / "data" / "grid.pkl"); show("all 60 cells", A.mean(axis=1))
    for m in (2, 3): show(f"chain, {m}x costs", chain(P, mult=m)[0])
    show("chain, my higher spread charged", chain(P, charge=mine)[0])
    show("chain, one more day late", chain(P, delay=2)[0])
    fm = (disc.rolling(60, min_periods=40).mean() - disc - .2 * disc).where(elig)
    for th in (.01, .02): show(f"no learning, swap at {th}", sim(fm, r, cost * 0 + th / 4, 10, 2, charge=cost))
    g = np.random.default_rng(1); z = []
    for i in range(20):
        w = g.permutation(P["mix"].shape[1]); x = P["mix"].iloc[:, w]; x.columns = P["mix"].columns; z.append(float(stats(sim(x.where(elig), r, cost, 10, 2)["2006":])["cagr"]))
    print("fund labels shuffled, 20 runs: median, best", np.median(z), max(z))
