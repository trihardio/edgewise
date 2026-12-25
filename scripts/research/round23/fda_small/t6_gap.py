"""Every opening gap of a drug company over 15%, up or down: what follows from that opening, with an 8-K accepted since the last close or without. Yahoo names (opening prices)."""
from book import *
K8 = pd.read_parquet(UT / "k8.parquet", columns=["j", "k", "items", "et"]); ks = set(zip(K8.j.values.tolist(), K8.k.values.tolist())); out = []
for j in np.flatnonzero(DRUG & (SRC == 1)):
    r = np.nan_to_num(col("R", j)); o = col("O", j); p = col("P", j); g = np.log(o) + np.log1p(np.maximum(r, -.99)); u = np.flatnonzero((np.abs(g) > .14) & np.isfinite(p) & (np.arange(T) > 131) & (np.arange(T) < LS[j]) & (o > .2) & (o < 5))
    for t in u: out.append((j, t, (j, t) in ks))
d = pd.DataFrame(out, columns=["j", "k", "k8"]).sort_values(["j", "k"]); d["since"] = d.k - d.groupby("j").k.shift(1); d["sess"] = -1; e = study(d, (1, 2, 3, 5, 10, 21, 42)); e.to_parquet(W / "e_gap.parquet"); print(len(e)); e = e[(e.p >= 1) & (e.mc >= 2e7) & (e.mc < 2e9)]
f = e[~(e.since <= 21)]; hs = (1, 3, 5, 10, 21)
for lo, hi in ((-9, -.7), (-.7, -.35), (-.35, -.14), (.14, .3), (.3, .6), (.6, 9)):
    for k in (True, False): q = f[(f.gap > lo) & (f.gap <= hi) & (f.k8 == k)]; line(q, f"gap {100*np.expm1(lo):.0f}..{100*np.expm1(hi):.0f}% {'8-K' if k else 'no 8-K'}", hs)
