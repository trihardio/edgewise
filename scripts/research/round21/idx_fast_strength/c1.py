"""A book of its own on fast strength: strongest names over 20 sessions, bought only in good markets, held until they stop being strong. Weekly checks, wide band. One cash account, real lots, one tick and fees a side."""
from fs import *; import itertools, time
C, U, tk = m("C"), m("U"), m("tick"); S = roll_rank(pd.Series(BR).rolling(5).mean()); r20 = lagk(20); fin = np.isfinite(C); p20 = prank(r20); hi = m("hi"); r5 = m("r5"); a14 = m("a14")
r0 = Q(W0)["2011":]; sm20 = prank(pd.DataFrame(r20).rolling(5, min_periods=3).mean().to_numpy("float32")); vadj = prank(r20 / (m("vol60") + 1e-6)); mix = prank(np.nanmean(np.stack([p20, prank(hi), prank(lagk(60))]), 0))
SC = {"r20": p20, "r20 smooth": sm20, "r20/vol": vadj, "r20+high+r60": mix}
ENT = {"any": np.ones((T, N), bool), "high": np.asarray(hi) > .95, "low tick": np.asarray(tk) < .007, "high, low tick": (np.asarray(hi) > .95) & (np.asarray(tk) < .007)}
week = ((np.arange(T) - at("2010-01-04")) % 5 == 0)[:, None]; full20 = {k: prank(v, fin) if k == "r20" else v for k, v in SC.items()}
def book(sc, ent, thr, ex, K, shut=False, wk=True, **k):
    p = SC[sc]; s = U & (p > .8) & ENT[ent] & (S >= thr)[:, None] & (C > m("ma50"))
    if wk: s = s & week
    if ex == "rank<.6": x = (np.nan_to_num(p, nan=0) < .6) & (week if wk else True)
    elif ex == "rank<.4": x = (np.nan_to_num(p, nan=0) < .4) & (week if wk else True)
    elif ex == "ma50": x = C < m("ma50")
    elif ex == "trail": x = C < m("h22") - 2.5 * m("a22")
    if shut: x = x | (S < .4)[:, None]
    return run([sleeve(np.where(s, p, np.nan).astype("float32"), x.astype("uint8"), K, stop=5.)], rate=KW["rate"], **k)
if __name__ == "__main__":
    R = {}; t = time.time()
    for v in itertools.product(SC, ENT, (0., .4, .6), ("rank<.6", "rank<.4", "ma50", "trail"), (10, 20), (False, True)):
        if v[2] == 0 and v[5]: continue
        R["|".join(map(str, v))] = book(v[0], v[1], v[2], v[3], v[4], v[5]).astype("float32")
    R = pd.DataFrame(R); R.to_parquet(D / "c1.parquet"); log("c1", R.shape[1], "stand-alone book on 20-session strength: score, entry filter, market state, exit, names"); print(R.shape, round(time.time() - t), "s")
    X = R["2011":]; e = X.sub(bl.reindex(X.index), axis=0); sh = e.mean() / e.std() * 243 ** .5; cg = X.apply(cagr); d = pd.DataFrame(dict(cagr=cg, xsh=sh, dd=X.apply(dd), corr=X.corrwith(r0), a=e[:"2018"].mean() / e[:"2018"].std() * 15.6, b=e["2019":].mean() / e["2019":].std() * 15.6)).round(2)
    q = d.index.to_series().str.split("|", expand=True)
    for i, nm in enumerate(("score", "entry", "state", "exit", "names", "shut")): print(nm, d.groupby(q[i])[["cagr", "xsh", "dd", "corr"]].median().round(2).to_dict("index"))
    print(d.sort_values("xsh", ascending=False).head(12).to_string()); print("spearman of the Sharpe, 2011-18 against 2019-26", round(d.a.corr(d.b, method="spearman"), 2))
    z = lambda x: x.mean() / x.std(); E = R.sub(bl.reindex(R.index), axis=0)
    for M in (1, 10, 40):
        ch = pd.concat([X.loc[X.index.year == y, z(E[E.index.year < y]).nlargest(M).index].mean(axis=1) for y in range(2013, 2027)]); line(f"rolling, best {M} by Sharpe", ch, r0["2013":], True); print("   corr with the Vote Book", round(ch.corr(r0), 2))
