"""Step 2: which books are one bet, and what each new book adds to the three round 19 mixes."""
from mix import *
R = load(); R.to_parquet(H / "data/R.parquet"); T = plan_table(R); T.to_csv(H / "books.csv", float_format="%.4f")
new, old = list(NEW), list(OLD); wk = lambda X: (1 + X.fillna(0)).resample("W").prod().where(X.notna().resample("W").sum() > 2) - 1
W = wk(R[:END]); D = R[:END]; Cd, Cw = D.corr(min_periods=200), W.corr(min_periods=50); M = np.maximum(Cd, Cw)
print("pairs at 0.6 or more:"); print("; ".join(f"{a}-{b} {Cd.loc[a,b]:.2f}/{Cw.loc[a,b]:.2f}" for i, a in enumerate(M) for b in list(M)[i+1:] if M.loc[a, b] >= .6))
mix = {a: pd.read_csv(P19 / f"returns_{a}.csv", index_col=0, parse_dates=True).ret for a in ("steady", "aggressive", "moonshot")}
PLANNED = dict(steady=.124, aggressive=.168, moonshot=.221)               # round 19 reviewer's corrected plan
rows = []
for n in new + ["leaders", "cef"]:
    o = M.loc[n, [k for k in old if k != n]].dropna(); top = o.idxmax(); r = dict(book=n, twin=top, corr=round(o.max(), 2))
    for a, x in mix.items():
        z = pd.concat([wk(R[[n]])[n], (1 + x).resample("W").prod() - 1], axis=1).dropna(); y, q = z.iloc[:, 0], z.iloc[:, 1]; be = np.cov(y, q)[0, 1] / q.var(); al = y.mean() - CASH / 52 - be * (q.mean() - CASH / 52); e = y - be * q; iv = e.std() * 52 ** .5
        t = al / (e.std() / len(z) ** .5); vq = q.std() * 52 ** .5; ir = al * 52 / iv; sm = (q.mean() * 52 - CASH) / vq
        pir = (T.plan[n] - CASH - be * (PLANNED[a] - CASH)) / iv; ps = (PLANNED[a] - CASH) / vq
        r |= {a[:2] + "_corr": round(y.corr(q), 2), a[:2] + "_alpha": round(5200 * al, 1), a[:2] + "_t": round(t, 1), a[:2] + "_test+": round(100 * vq * ((sm ** 2 + max(ir, 0) ** 2) ** .5 - sm), 1), a[:2] + "_plan+": round(100 * vq * ((ps ** 2 + max(pir, 0) ** 2) ** .5 - ps), 1)}
    rows.append(r | dict(plan=round(100 * T.plan[n], 1), psr=round(T.psr[n], 2)))
O = pd.DataFrame(rows).set_index("book"); O.to_csv(H / "adds.csv"); print(O.drop(columns=[c for c in O if c.startswith("mo_") and "plan" not in c]).sort_values("ag_plan+", ascending=False).to_string())
