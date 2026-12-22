"""How fast could a cross-section test settle it: monthly rank correlation of the score with the next month's return, all ranked stocks."""
from lib import *
m = prep(panel()); T = clean(m, tables()); pr = profits(m, T, ep="ttm_l", su="ttm_l"); C = m["TR"].ffill().to_numpy(); idx = m["C"].index; o = {}; ok = score(m, *pr); D = list(ok.index)
for n, u in dict(F2=("sue", "ep", "hi"), HI=("hi",), PROFIT=("sue", "ep")).items():
    S = score(m, *pr, use=u); r = {}
    for d, z in zip(D[:-1], D[1:]):
        j = np.where(ok.loc[d].notna())[0]
        if len(j) >= 45: r[idx[d]] = pd.Series(S.loc[d].to_numpy()[j]).corr(pd.Series(C[z + 1, j] / C[d + 1, j]), method="spearman")
    r = pd.Series(r); k = r.mean() / r.std(); o[n] = dict(mean_ic=round(r.mean(), 3), t=round(k * len(r) ** .5, 2), t_design=round(r[:"2024-12"].mean() / r[:"2024-12"].std() * len(r[:"2024-12"]) ** .5, 2), t_2025_on=round(r["2025":].mean() / r["2025":].std() * len(r["2025":]) ** .5, 2), months=len(r), months_80pct_power=round((2.49 / k) ** 2))
save("power", o); print(json.dumps(o, default=float))
