"""Coins: how many people star, fork or push a project's code for how much money trades in it ("watched by builders, not by traders"). Rolling choice inside the family, legs, controls for age and size."""
from lib2 import *
L, P = coins(); idx = P.idx.tz_localize(None); lr = np.log(P.c.where(P.c > 0)).diff(); r28, r90 = (lr.rolling(n, min_periods=n // 2).sum() for n in (28, 90)); S0 = "2020-07-01"; cal = pd.date_range("2019-01-01", idx[-1])
lq = np.log(P.med.where(P.med > 0)); age = np.log(P.age.astype(float)); gm = pd.read_csv(ME / "data/map_coin.csv", keep_default_na=False).set_index("sym").gh; gm = {s: g.split("|")[:3] for s, g in gm.items() if g and s in P.cols}
h = pd.read_parquet(ME / "data/gh.parquet").groupby(["o", "d"]).sum().reset_index()


def grid(val, n):
    x = h.pivot_table(index="d", columns="o", values=val, aggfunc="sum").reindex(cal).fillna(0); y = pd.DataFrame({s: x[[k for k in ks if k in x]].sum(axis=1) for s, ks in gm.items() if any(k in x for k in ks)}).rolling(n, min_periods=n).sum()
    y = y.where(y.rolling(91).max() > 0).reindex(idx); y.index = P.idx; return y.reindex(columns=P.cols)


if __name__ == "__main__":
    out = {}; legs = {}
    for val in ("star", "fork", "devs", "ppl"):
        for n in (28, 91, 182):
            X = np.log(grid(val, n) + 1)
            for top in (100, 250):
                u = P.uni(top, 1e6)
                for ctl, Z in (("lq", [lq]), ("lq,r90", [lq, r90]), ("lq,age", [lq, age])):
                    E = resid(X.where(u), Z)
                    for H in (7, 28):
                        for q in (.2, .33):
                            T = L.hold(L.fifths(P, E, q=q, min_names=20), H); k = f"{val} {n} top{top} {ctl} H{H} q{q}"; out[k] = L.pnl(P, T)[S0:]; log("coin_builders", k, out[k], 365)
        k = [c for c in out if c.startswith(val)]; print(val, "versions", len(k), "median sr", round(np.median([st(out[c], 365)["sr"] for c in k]), 2), "share > 0", np.mean([st(out[c], 365)["sr"] > 0 for c in k]).round(2), flush=True)
    D = pd.DataFrame(out); D.to_parquet(ME / "out/coin4.parquet"); s = D.apply(lambda v: st(v, 365)["sr"]); par = s.index.str.split()
    for j, nm in ((1, "window"), (2, "top"), (3, "control"), (4, "H"), (5, "q")): print(nm, s.groupby([p[j] for p in par]).median().round(2).to_dict())
    for look in (None,):
        x, nm = roll_pick(D, 2022, 365); show("rolling best one", x, 365, "coin_builders_roll"); print(nm)
    f = lambda n: pd.concat([D.loc[D.index.year == y, (D[D.index.year < y].mean() / D[D.index.year < y].std()).sort_values(ascending=False).index[:n]].mean(axis=1) for y in range(2022, 2027)]); show("rolling best 10", f(10), 365, "coin_builders_roll"); show("all versions averaged", D.mean(axis=1), 365, "coin_builders_roll"); show("stars only averaged", D[[c for c in D if c.startswith("star")]].mean(axis=1), 365)
    # legs of the star book, and the share of new coins in the short leg
    E = resid(np.log(grid("star", 91) + 1).where(P.uni(250, 1e6)), [lq]); T = L.hold(L.fifths(P, E, q=.2, min_names=20), 28); show("star 91 long leg", L.pnl(P, T.clip(lower=0) * 2)[S0:], 365); show("star 91 short leg", L.pnl(P, T.clip(upper=0) * 2)[S0:], 365); show("market (all ranked, equal)", L.pnl(P, L.hold(E.notna().astype(float).div(E.notna().sum(axis=1).clip(lower=1), axis=0), 28))[S0:], 365)
    A = P.age.where(T != 0); print("median age days, long", {y: int(v) for y, v in A.where(T > 0).stack().groupby(level=0).median().groupby(lambda t: t.year).mean().items()}, "short", {y: int(v) for y, v in A.where(T < 0).stack().groupby(level=0).median().groupby(lambda t: t.year).mean().items()}); w = T.iloc[-1]; print("long now", w.nlargest(8).index.str[8:-4].tolist(), "short now", w.nsmallest(8).index.str[8:-4].tolist())
