"""Lab's trades (plain 2.5, under $50m, 2014-26) against mine, row by row"""
from bk import *
D = Path(__file__).resolve().parents[1] / "ndx_earnings/data"; z = np.load(W / "base.npz"); cik = {str(c): i for i, c in enumerate(z["cik"])}
v = pd.read_parquet(D / "echo4.parquet", columns=["t", "q", "sp", "asp", "gp", "r_o30", "r_o31", "g_o30", "mc", "dv", "sd", "be", "nas", "y"]); pc = np.load(D / "pan.npz", allow_pickle=True)["cik"]; v["i"] = [cik.get(str(pc[q]), -1) for q in range(len(pc))] and np.array([cik.get(str(c), -1) for c in pc])[v.q]
S = load(); S = S[S.have & np.isin(month[S.t], list(RM)) & (S.t <= np.flatnonzero(days <= np.datetime64("2026-02-28"))[-1])]; a0 = allsess(2014)[0]
mine = trades(tradable(S)); mine = mine[mine.t >= a0]; mine["h"] = mine.d * (mine.g - mine.beta * mine.gq); lab = v[(v.asp > 2.5) & (v.dv < 5e7) & (v.t >= a0) & v.r_o30.notna()].copy(); lab["h"] = lab.sp * lab.r_o30
m = lab.merge(mine[["t", "i", "pm", "h", "g"]], on=["t", "i"], how="outer", suffixes=("_l", "_m"), indicator=True); f = lambda s: (len(s), round(1e4 * s.mean(), 1), round(s.mean() / s.std() * len(s) ** .5, 1))
print("lab", f(lab.h), "mine", f(mine.h)); b = m[m._merge == "both"]; print("both", len(b), "lab's", f(b.h_l), "mine", f(b.h_m), "corr", round(b.h_l.corr(b.h_m), 3)); print("lab only", f(m.h_l[m._merge == "left_only"]), "mine only", f(m.h_m[m._merge == "right_only"]))
# why: my signal on the lab-only rows and the reverse
x = m[m._merge == "left_only"][["t", "i", "sp", "asp", "h_l"]].merge(S[["t", "i", "pm", "mc", "dv", "pp", "O", "since"]], on=["t", "i"], how="left"); print("lab-only rows: not in my signal table", x.pm.isna().mean(), "my |signal| quantiles", x.pm.abs().quantile([.1, .5, .9]).round(2).tolist(), "lab |s|", x.asp.quantile([.1, .5, .9]).round(2).tolist())
y = m[m._merge == "right_only"][["t", "i", "pm", "h_m"]].merge(v[["t", "i", "asp", "sp", "dv"]], on=["t", "i"], how="left"); print("mine-only rows: not in lab table", y.asp.isna().mean(), "lab |signal|", y.asp.quantile([.1, .5, .9]).round(2).tolist())
z1 = v[["t", "i", "sp", "asp"]].merge(S[["t", "i", "pm", "dg"]], on=["t", "i"]); print("corr of the two signals on", len(z1), "rows", round((z1.sp * z1.asp).corr(z1.pm.fillna(0)), 3))
print("lab by year", lab.assign(yr=year[lab.t]).groupby("yr").h.agg(["size", "mean"]).round(4).T.to_string())
# missing entries
u = tradable(S); u = u[(u.pm.abs() > 2.5) & (u.t >= a0)]; u = u.assign(h=np.sign(u.pm) * ((1 / u.O - 1) - u.beta * u.qoc)); no = u.o1.isna(); print("daily-table result (Yahoo open to close): with minutes", f(u.h[~no].dropna()), "without minutes", f(u.h[no].dropna()), "no Yahoo open either", int((no & u.O.isna()).sum()), "of", int(no.sum()))
