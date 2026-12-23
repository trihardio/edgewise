"""Real IBKR borrow fee and shares on offer (2026-12-23) of stocks with a recent filing event, beside the fee the model charges."""
from rulebook import *
from feefit import charge, features as _f
b = pd.read_csv(W / "borrow/usa_2026-12-23.txt", sep="|", skiprows=1, dtype=str); b.columns = [c.strip("#") for c in b.columns]; b = b[b.CUR == "USD"]; b["fee"] = pd.to_numeric(b.FEERATE, errors="coerce"); b["av"] = pd.to_numeric(b.AVAILABLE.str.replace(">", ""), errors="coerce"); b["sym"] = b.SYM.str.replace(" ", "-"); b = b.dropna(subset=["fee"]).drop_duplicates("sym").set_index("sym")
e, t = events(); FE = feemat(); from k8ev import agecol; FP = agecol(); s = pd.read_parquet(W / "ev_s.parquet", columns=["o", "s_f", "s_fs"]).set_index("o"); e = e.join(s); q1 = np.nanquantile(e.s_f[e.y == 2026], .01)
z = e[(e.k >= T - 84) & (LAST[e.j.values] >= T - 3)].copy(); z["sym"] = YS[z.j.values]; z["real"] = z.sym.map(b.fee); z["av"] = z.sym.map(b.av); z["mod"] = 100 * FE[T - 1, z.j.values]; z["ag"] = T - FP[z.j.values]; z["usd"] = z.av * np.array([P[LAST[j], j] for j in z.j.values])
def ln(lab, o):
    q = z.loc[z.index.intersection(o)].drop_duplicates("j"); f = q[q.real.notna()]; print(f"{lab:26s} n {len(q):4d} not in file {q.real.isna().mean() * 100:3.0f}% | real mean {f.real.clip(upper=300).mean():5.1f} med {f.real.median():5.2f} q90 {f.real.quantile(.9):5.1f} | model mean {f['mod'].mean():5.1f} | shares on offer under $100k {100 * (f.usd < 1e5).mean():3.0f}%", flush=True)
ln("all", z.index)
for ty in ("8-K 3.02+1.01 not 2.03", "8-K 3.02", "8-K 2.01+3.02", "8-K 5.01", "form S-1", "form 424B3", "form EFFECT", "form 424B5", "form NT", "form DFAN14A", "says prefund", "says cequity"): o = t[t.ty == ty].o.values; ln(ty, o); ln("   age under 500", z.index[np.isin(z.index, o) & (z.ag < 500)])
ln("model worst 1%", z.index[z.s_f <= q1]); ln("   age under 500", z.index[(z.s_f <= q1) & (z.ag < 500)]); print("dead or SEC-priced names in the panel whose model age is wrong:", int(((SRC == 0) & (FP > 0)).sum()), "of", N)
