"""After the read (description only): mean R by residual-momentum percentile, 2020-26 (the frozen second reading), concentration, open trades,
paired t of the layer. No version chosen here."""
from layers import *
m = load(sealed=True); f = feats(m); P = prep(m); idx = P["idx"]; a, b = idx.searchsorted(pd.Timestamp("2020-01-01")), len(idx); U = m["liq"] | m["mid"]; RR = rules(m, P, U); x = f["resmom"].to_numpy(float); out = []
D = pd.read_parquet("cache/resq.parquet"); D = D[(D.tier == "1bn") & (D.k == 1)]
for r, R in RR.items():
    T = trades(P, R, a, b); T["q"] = trail_pct(x, R["s"])[T.s, T.j]; T["d"] = idx[T.e.to_numpy()]; T["open"] = T.x == b - 1; T2 = trades(P, R, a, b, k=2.); T["r2"] = T2.r.to_numpy() if len(T2) == len(T) else np.nan; T.assign(sym=[m["C"].columns[j] for j in T.j]).to_parquet(f"out/post_{r}.parquet")
    for lo, hi in ((0, 1.01), (0, .5), (.5, .8), (.8, .9), (.9, 1.01)):
        g = T[(T.q >= lo) & (T.q < hi)]; g = g[g.q != .99]; h = D[(D.rule == r) & (D.q >= lo) & (D.q < hi)]; mo = g.groupby(g.d.dt.to_period("M")).r.agg(["sum", "size"]); rng = np.random.default_rng(1); bs = [(lambda z: z["sum"].sum() / z["size"].sum())(mo.iloc[rng.integers(0, len(mo), len(mo))]) for _ in range(1000)]
        no = g[~g.d.dt.year.isin([2021, 2025])]; w = g.r[g.r > 0]; l = g.r[g.r <= 0]
        out.append([r, f"{lo}-{min(hi, 1)}", len(h), h.r.mean(), len(g), len(g) / 6.9, g.r.mean(), g.r2.mean(), np.percentile(bs, 5), 100 * (g.r > 0).mean(), 100 * -l.mean() / (w.mean() - l.mean()), g.r.sort_values()[:-5].mean(), len(no), no.r.mean(), g.r.sum() / 6.9])
Z = pd.DataFrame(out, columns="rule q dn dR n n_yr R R2x p5 win be R_ex5 n_x2125 R_x2125 totR_yr".split()).round(2); Z.to_csv("out/post_q.csv", index=False); print(Z.to_string(index=False))
for r in RR:
    e = {n: pd.read_parquet(f"out/sealed_{r}_{n}.parquet").pct_change().fillna(0).mean(axis=1) for n in ("base", "F1", "F2")}
    for n in ("F1", "F2"): d = e[n] / e[n].std() - e["base"] / e["base"].std(); d = d.groupby(d.index.to_period("M")).sum(); print(r, n, "paired t", round(d.mean() / d.std() * len(d) ** .5, 2), end=" | ")
    T = pd.read_parquet(f"out/sealed_T_{r}_base.parquet"); T["p"] = T.got - T.paid; s = T.groupby("sym").p.sum().sort_values(ascending=False); print("top 10 names share of gain", round(s[:10].sum() / s.sum(), 2), "names", len(s))
c = context(m, f, P, RR); sh = c["shock"][a:b] > 0; st = sh & ~sh.shift(1, fill_value=False); print("shock starts", st.groupby(st.index.year).sum().to_dict()); print("last bar", idx[-1])
