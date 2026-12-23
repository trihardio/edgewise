"""IDX books without attention, names drawn at random when slots are short: 12 seeds, (a) stocks with an article, (b) every liquid stock; then the joined book without attention for each seed, and the paired difference."""
from joint import *
import i1
M, Mo = i1.att(), i1.att(True); own = [X["a3"].notna() & X["a28"].notna() & X["yoy28"].notna() for X in (M, Mo)]; out = {}
for s in range(12):
    nz = pd.DataFrame(np.random.default_rng(s).random(i1.c.shape), i1.D, i1.N)
    for nm, u in (("art", own), ("all", [i1.liq, i1.liq])):
        if nm == "all" and s > 5: continue
        G = [i1.grid({"none": (i1.liq & o).astype(float)}, rnd=nz) for o in u]; out[f"{nm}{s}"] = chain(G[0]["2016-07":], 2019, pre=G[1]["2008-12":"2013-08"])[0]
N = pd.DataFrame(out); N.to_parquet(ME / "data/none_idx.parquet"); S = {c: st(N[c]["2019-04":], 261) for c in N}
for g in ("art", "all"): print("IDX no attention", g, "cagr", np.round([S[c]["cagr"] for c in N if c.startswith(g)], 1), "sr mean", round(np.mean([S[c]["sr"] for c in N if c.startswith(g)]), 2))
X = {m: rd(f"luck_{m}_x") for m in ("idx", "coin", "us")}; F0 = {"idx": 2019, "coin": 2022, "us": 2019}; o = lambda x, y0: (x[str(y0):].dropna(), {y: x.dropna() for y in range(2019, 2027)}); J = lambda d: join({m: o(s, F0[m]) for m, s in d.items()}, vol_own=False)[0]
real = J({m: X[m].real for m in X}); R = {c: J({"idx": N[c], "coin": X["coin"].none, "us": X["us"].none}) for c in N if c.startswith("art")}; q = np.array([(st(x, 261)["sr"], st(x, 261)["cagr"], st(x, 261)["dd"]) for x in R.values()]); print("joined without attention, 12 seeds: sr", q[:, 0].round(2), "cagr", q[:, 1].round(1), "dd mean", q[:, 2].mean().round(1)); line("joined real", real, 261); av = pd.DataFrame(R).mean(axis=1); line("joined none, seeds averaged", av, 261)
d = (np.log1p(real) - np.log1p(av)).resample("W").sum(); d = d[d.index >= "2019-04"]; print("attention minus none, a year %", round(d.mean() * 52 * 100, 1), "t", round(d.mean() / d.std() * len(d) ** .5, 2), "by year", (d.groupby(d.index.year).sum() * 100).round(0).to_dict()); av.to_csv(ME / "data/joint_none.csv")
# the same difference on the lab's own saved grids, both sides chosen the same way (IDX reads 2008-13 on neither side)
O_ = AT.parent / "out"
def nz_(x):
    i = pd.DatetimeIndex(x.index); x.index = i.tz_localize(None) if i.tz is not None else i; return x.astype("f8")
f = lambda n: nz_(pd.read_parquet(O_ / f"{n}.parquet")); g = {"idx": ("idx3", "idx3_base"), "coin": ("coin6", "coin6_base"), "us": ("us_book", "us_book_base")}; Z = {0: {}, 1: {}}
for m, ab in g.items():
    for k in (0, 1): x = f(ab[k]).drop(columns="ALL", errors="ignore"); x = x.apply(wd) if m == "coin" else x; Z[k][m] = picks(x, F0[m])
for k, nm in ((0, "lab grids, attention"), (1, "lab grids, none")):
    Z[k]["j"] = join({m: Z[k][m] for m in g}, vol_own=False)[0]; line(nm, Z[k]["j"], 261)
d = (np.log1p(Z[0]["j"]) - np.log1p(Z[1]["j"])).resample("W").sum(); print("lab grids difference a year %", round(d.mean() * 5200, 1), "t", round(d.mean() / d.std() * len(d) ** .5, 2))
