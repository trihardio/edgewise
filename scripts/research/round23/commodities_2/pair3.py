"""The mix in its 11 small contracts, whole contracts, on top of the six books. And its luck checks."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import pair2 as P2; from pair2 import *
for K in (20, 40, 100):
    s = g(pd.read_parquet(H / f"data/small_{K}k.parquet").ret); n = f"small{K}"
    for nm, z in ((n, s + bill / 365), (n + "_top", s - .15 * .02 / 365)): add(nm, z, .5, .010)          # on top: margin of 15% costs 2% a year more than it earns
T = plan(R, [n for n in T.index if not n.endswith("_top")] + ["small20", "small40", "small100"])
for n in list(B) + list(NEWB) + ["small20", "small40", "small100"]: t = T.loc[n].copy(); t["mean"] -= bill; t["plan"] -= bill; T.loc[n + "_top"] = t
D = dense(R, list(T.index)); P2.D = D; P2.T = T; print((T.loc[["small20", "small40", "small100"], ["years", "mean", "vol", "a", "b", "plan"]] * [1, 100, 100, 100, 100, 100]).round(1).to_string()); print(R.loc["2012":END, N6 + ["small40"]].rolling(5).sum().iloc[::5].corr().small40.round(2).to_dict())
for fc in (1., 2.):
    base = M.row(R, R2, D, T, "six", N6, fc=fc); print(f"crypto {fc:.0f}x: plan {base['plan']}, bad {base['bad']}"); one("small40, own money", N6 + ["small40"], fc, base)
    for n, x in (("small20", .2), ("small40", .2), ("small40", .4), ("small40", .6), ("small100", .4)): TOPX[n + "_top"] = x; one(f"{n} on top {x}", N6 + [n + "_top"], fc, base)
    TOPX["small40_top"] = .4; zero = R["small40_top"].copy(); R["small40_top"] = zero - zero.mean(); R2["small40_top"] = R["small40_top"]; T.loc["small40_top", ["mean", "plan"]] = 0.; one("  the same swings with no edge", N6 + ["small40_top"], fc, base); R["small40_top"] = zero; R2["small40_top"] = zero - .01 / 365; T.loc["small40_top", ["mean", "plan"]] = (T.loc["small40", ["mean", "plan"]] - bill).to_numpy()
co = g(pd.read_parquet(H / "data/china_open.parquet").ret); jj = pd.concat([g(pd.read_parquet(H / "data/small_40k.parquet").ret), co], axis=1).dropna().sum(axis=1); add("pairopen", jj + bill / 365, .45, .02); add("pairopen_top", jj - .3 * .02 / 365, .45, .02)
T = plan(R, [n for n in T.index if not n.endswith("_top")] + ["pairopen"])
for n in list(B) + list(NEWB) + ["small20", "small40", "small100", "pairopen"]: t = T.loc[n].copy(); t["mean"] -= bill; t["plan"] -= bill; T.loc[n + "_top"] = t
D = dense(R, list(T.index)); P2.D = D; P2.T = T
for fc in (1., 2.): base = M.row(R, R2, D, T, "six", N6, fc=fc); TOPX["pairopen_top"] = .4; one("the pair a foreigner can hold, 0.4", N6 + ["pairopen_top"], fc, base); one("the same, own money", N6 + ["pairopen"], fc, base)
