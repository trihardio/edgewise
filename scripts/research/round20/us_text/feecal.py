"""Real against model fee by model level, for stocks with a paper-selling filing in the last 126 sessions and for all others ($300m+, $3+)."""
from rulebook import *
from k8ev import agecol
b = pd.read_csv(W / "borrow/usa_2026-12-23.txt", sep="|", skiprows=1, dtype=str); b.columns = [c.strip("#") for c in b.columns]; b = b[b.CUR == "USD"]; b["fee"] = pd.to_numeric(b.FEERATE, errors="coerce"); b["sym"] = b.SYM.str.replace(" ", "-"); fx = b.dropna(subset=["fee"]).drop_duplicates("sym").set_index("sym").fee
e, t = events(); FE = feemat(); FP = agecol(); pr = np.array(P[T - 1]); j = np.flatnonzero((LAST >= T - 3) & (SRC == 1) & (np.array(MC[T - 1]) >= 3e8) & (pr >= 3)); z = pd.DataFrame({"j": j, "real": pd.Series(YS[j]).map(fx).values, "mod": 100 * FE[T - 1, j], "age": T - FP[j]}).dropna()
S_ = ["8-K 3.02+1.01 not 2.03", "8-K 2.01+3.02", "8-K 3.02", "form S-1", "form 424B3", "form EFFECT", "form NT", "8-K 3.02+5.02"]; r = e[e.k >= T - 126]; r = r[r.index.isin(t[t.ty.isin(S_)].o)]; z["ev"] = z.j.isin(r.j); z["m"] = z["mod"].round(1)
for lab, q in (("paper sellers", z[z.ev]), ("others", z[~z.ev]), ("young", z[z.age < 500]), ("young sellers", z[(z.age < 500) & z.ev])):
    print(lab, len(q)); print(q.groupby("m").real.agg(n="size", mean="mean", med="median", under30=lambda x: x[x < 30].mean(), over30=lambda x: (x >= 30).mean(), over100=lambda x: (x >= 100).mean()).round(2).T.to_string())
print(z[z.ev & (z.real > 30)].assign(s=lambda d: YS[d.j]).sort_values("real", ascending=False)[["s", "real", "mod", "age"]].head(14).round(1).to_string(index=False))
