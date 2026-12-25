"""The same morning (news-only 8-K, opening 13%+ lower) outside drugs; entry at the first close instead of the opening; day by day."""
from book import *
f_ = W / "e_gdx.parquet"
if not f_.exists():
    K8 = pd.read_parquet(UT / "k8.parquet", columns=["j", "k", "items", "et"]); K8 = K8[~DRUG[K8.j.values]]; g8 = K8.groupby(["j", "k"]).agg(items=("items", lambda x: ",".join(x.fillna(""))), et=("et", "max")).reset_index(); g8 = g8[(g8.k > 130) & (g8.k < T)]
    keep = np.zeros(len(g8), bool); g8 = g8.sort_values(["j", "k"]).reset_index(drop=True)
    for j, g in g8.groupby("j"):
        r = np.nan_to_num(col("R", j)); o = col("O", j); k = g.k.values; x = np.log(o[k]) + np.log1p(np.maximum(r[k], -.99)); keep[g.index.values] = np.nan_to_num(x) < -.1
    g8 = g8[keep]; g8["sess"] = -1; study(g8, (1, 2, 3, 5, 10, 21, 42)).to_parquet(f_)
hs = (1, 3, 5, 10, 21)
for nm, p in (("drug", "e_gd.parquet"), ("other", "e_gdx.parquet")):
    d = pd.read_parquet(W / p); d = d[(d.p >= 1) & (d.mc >= 2e7) & (d.mc < 2e9) & (d.gap > -3) & (d.op == 1)].copy(); I = d["items"]; d["news"] = I.str.contains("8.01|7.01") & ~I.str.contains("2.02|3.02|1.01"); d["pa"] = d.p * np.exp(d.gap); d = d[d.pa >= 1]
    for a, b in ((-.223, -.1), (-9, -.223)):
        q = d[(d.gap < b) & (d.gap >= a)]; line(q[q.news], f"{nm} news only, gap {100*np.expm1(a):.0f}..{100*np.expm1(b):.0f}", hs, "i"); line(q[~q.news], f"{nm} other 8-K", hs, "i")
    q = d[d.news & (d.gap < -.14)]; c = q.copy(); print(nm, "from the first close:", " ".join(f"{h}: {100 * cm(((1 + c[f'r{h}']) / (1 + c.r1) - 1 - (c[f'r{h}'] - c[f'i{h}'] - c.r1 + c.i1)).values, c.k)[0]:+.1f} ({cm(((1 + c[f'r{h}']) / (1 + c.r1) - 1 - (c[f'r{h}'] - c[f'i{h}'] - c.r1 + c.i1)).values, c.k)[1]:+.1f})" for h in (3, 5, 10, 21)), "fee", round(q.fee.mean(), 2), "hs", round(q.hs.mean(), 4))
