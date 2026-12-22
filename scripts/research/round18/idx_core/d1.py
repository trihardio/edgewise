"""Design only: trades by residual-momentum percentile (against the same rule's earlier signals; signals before 60 exist are dropped)."""
from layers import *
m, f, P = setup(); idx = P["idx"]; a, b = idx.searchsorted(pd.Timestamp("2005-01-01")), len(idx); x = f["resmom"].to_numpy(float); fw = []
for tn, U in (("1bn", m["liq"] | m["mid"]), ("5bn", m["liq"])):
    RR = rules(m, P, U)
    for r, R in RR.items():
        q = trail_pct(x, R["s"]); T1, T2 = trades(P, R, a, b), trades(P, R, a, b, k=2.)
        for T, k in ((T1, 1), (T2, 2)): T["q"] = q[T.s, T.j]; T["k"] = k; T["rule"] = r; T["tier"] = tn; T["d"] = idx[T.e.to_numpy()]; fw.append(T[T.q != .99])
A = pd.concat(fw); A.to_parquet("cache/resq.parquet")
def row(q): o = odd(q.d); y = q.groupby(q.d.dt.year).r.mean(); s = q.r.sort_values(); return [len(q), len(q) / 15, q.r.mean(), q.r[o].mean(), q.r[~o].mean(), 100 * (q.r > 0).mean(), q.r.median(), s[:-5].mean(), f"{(y > 0).sum()}/{len(y)}", q.r.sum() / 15]
out = []
for (tn, k, r), g in A.groupby(["tier", "k", "rule"]):
    for lo in (0, .5, .7, .8, .9): out.append([tn, k, r, lo] + row(g[g.q >= lo]))
D = pd.DataFrame(out, columns="tier cost rule q>= n n_yr R odd even win med R_ex5best yrs totR_yr".split()).round(2); D.to_csv("out/d1_resq.csv", index=False)
print(D[(D.tier == "1bn") & (D.cost == 1)].drop(columns=["tier", "cost"]).to_string(index=False)); print(D[((D.tier == "5bn") | (D.cost == 2)) & (D["q>="] >= .8)].drop(columns=["med", "yrs"]).to_string(index=False))
g = A[(A.tier == "1bn") & (A.k == 1) & (A.rule == "v10") & (A.q >= .8)]; print(g.groupby(g.d.dt.year).r.agg(["size", "mean"]).round(1).T.to_string())
