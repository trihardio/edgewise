"""US market neutral: long past winners whose readers grow, short past winners whose readers fall away. Half the list value each way (1 long, 1 short per unit of money, no net market). Both legs pay 5 bp a side, the short
leg 1% a year borrow; cash interest on the deposit left out. us_ls.py run | luck SEED N"""
import sys; mode = sys.argv[1]; SEED, ND = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 0); sys.argv = [sys.argv[0], "none"]
import us_book as U
from us_lib import *
from lib2 import st, show, log
n = len(U.K); RAWV = {k: np.array(np.load(O / f"F_{k}.npy", mmap_mode="r")[:, U.K]) for k in ("a3", "a28", "yoy28")}; ser = lambda p: p.mean() / p.std()
CM = U.rk(np.nanmean(np.stack([U.M[k] for k in U.M]), 0)); MM = {"all4": CM, "m252_21": U.M["m252_21"], "hi52": U.M["hi52"]}
def books(p=None, k=1.0):
    F = {a: U.rk(x if p is None else x[:, p]) for a, x in RAWV.items()}; F["mix"] = (F["a3"] + F["a28"] + F["yoy28"]) / 3; F["slow"] = (F["a28"] + F["yoy28"]) / 2; X, tn = {}, {}
    for m, x in MM.items():
        for q in (.1, .2):
            for f in ("mix", "slow", "yoy28"):
                y = np.where(x > 1 - q, F[f], np.nan); z = U.rank(y)
                for H in (5, 10, 21, 42): a, ta = U.ret(U.weights(z > .67, H), k); b, tb = U.ret(U.weights(z < .33, H), -k); X[f"{m} {q} {f} H{H}"] = a - b - .01 / 252; tn[f"{m} {q} {f} H{H}"] = ta + tb
    return pd.DataFrame(X), tn
def chain(M, n=5): return pd.concat([M.loc[M.index.year == y, ser(M[M.index.year < y]).sort_values(ascending=False).index[:n]].mean(axis=1) for y in range(2019, 2027)])
if mode == "run":
    D, tn = books(); [log("us_ls", k, D[k], 252) for k in D]; D.astype("f4").to_parquet(ME / "out/us_ls.parquet"); s = D.apply(lambda v: st(v, 252)["sr"]); q = s.index.str.split()
    for j, nm in enumerate(("momentum", "width", "attention", "hold")): print(nm, s.groupby([z[j] for z in q]).median().round(2).to_dict())
    print("turnover a day", pd.Series(tn).groupby([z[3] for z in q]).median().round(3).to_dict()); show("72 averaged, all years", D.mean(axis=1)["2016-10":], 252); show("72 averaged, from 2019", D.mean(axis=1)["2019":], 252)
    x = chain(D); show("rolling 5", x, 252, "us_ls_roll"); show("rolling 1", chain(D, 1), 252, "us_ls_roll"); D2, _ = books(k=2.0); show("rolling 5, 2x cost", chain(D2), 252); x.rename("ret").rename_axis("date").to_csv(ME / "returns_us_readers_spread.csv")
    o = pd.read_parquet(ME / "data/etf_o.parquet").SPY; spy = (o.shift(-1) / o - 1).reindex(x.index).fillna(0); print("correlation with SPY", round(x.corr(spy), 2), "beta", round(x.cov(spy) / spy.var(), 2)); show("SPY", spy, 252); show("SPY + the spread (1 + 1)", spy + x, 252)
    for y in range(2019, 2027): print(y, list(ser(D[D.index.year < y]).sort_values(ascending=False).index[:5]))
else:
    rng = np.random.default_rng(SEED); art = np.flatnonzero(np.isfinite(RAWV["a28"]).any(0)); r = []
    for i in range(ND + 1):
        p = None
        if i: p = np.arange(n); p[art] = rng.permutation(art)
        D, _ = books(p); r.append((st(chain(D), 252)["sr"], st(D.mean(axis=1)["2019":], 252)["sr"])); pd.DataFrame(r, columns=["roll", "mean"]).to_csv(ME / f"out/us_ls_luck_{SEED}.csv", index=False)
    d = np.array(r); print("real", d[0].round(2), "luck", d[1:].mean(0).round(2), "+-", d[1:].std(0).round(2), "max", d[1:].max(0).round(2), "beats", (d[1:] < d[0]).mean(0).round(2))
