"""First map: model scores x book styles, 2011-2026. Nothing chosen here is claimed; see roll.py."""
from bk import *
from model import px
p = px(); L = pd.read_parquet(D / "long.parquet", columns=["i", "j", "smooth"]); a, b = p["idx"].searchsorted(pd.Timestamp("2011-01-01")), len(p["idx"]); G = gates(p); ex = trails(p)
N = {k: pct(wide(p, L, np.load(D / f"pred_{k}.npy"))) for k in ("ridge_r20", "ridge_r60", "ridge_tr", "lgb_r5", "lgb_r20", "lgb_r60", "lgb_tr")}; N["smooth"] = pct(wide(p, L, L.smooth))
N["ml_all"] = (N["lgb_r20"] + N["lgb_r60"] + N["lgb_tr"]) / 3; N["ml_tr2"] = (N["lgb_tr"] + N["ridge_tr"]) / 2; N["mix"] = (N["ml_all"] + N["smooth"]) / 2; N["mix2"] = (N["lgb_r60"] + N["smooth"]) / 2; N["tr_r60"] = (N["ml_tr2"] + N["lgb_r60"]) / 2
out = []
for n, S in N.items():
    for st, kw in {"month": dict(every=21), "week": dict(every=5), "trail": dict(exit=ex, minpct=.9), "trail_br": dict(exit=ex, minpct=.9, gate=G["br40"]), "month_br": dict(every=21, gate=G["br40"]), "month_exit": dict(every=21, gate=G["notbear"], gate_exit=True)}.items():
        r, T, inv, tu = sim(p, S, a, b, full=True, **kw); c, s, d = met(r); y = years(r); lo = met(r[r.index.year.isin([y_ for y_ in range(2011, 2027) if y_ not in (2021, 2025)])])[0]; out.append((n, st, c, s, d, lo, round(inv.mean(), 2), round(tu, 1), " ".join(str(v) for v in y.values())))
o = pd.DataFrame(out, columns="score style cagr sharpe dd ex2125 inv turn years".split()); o.to_csv(M_ if (M_ := ME / "out/t2.csv") else None, index=False)
print(o.pivot(index="score", columns="style", values="cagr").to_string()); print(o.pivot(index="score", columns="style", values="sharpe").to_string()); print(o.sort_values("sharpe").tail(12).to_string(index=False))
