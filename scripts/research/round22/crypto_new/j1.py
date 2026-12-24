"""Big-account venues: Hyperliquid share and trade size. More than coin size, age, calm and momentum? And next to the Gate facts?"""
from f3 import *
x = pd.read_parquet(D / "hl_daily.parquet"); q = x.pivot_table(index="t", columns="coin", values="usd", aggfunc="last"); n_ = x.pivot_table(index="t", columns="coin", values="n", aggfunc="last").astype(float); q = q[q.index < "2026-12-24"]; n_ = n_.reindex(q.index); bq = pd.DataFrame(P.qv, P.idx, P.coin); bq = bq.loc[:, ~bq.columns.duplicated()]
full = Pan("2023-03-01"); bq = pd.DataFrame(full.qv, full.idx, full.coin); bq = bq.loc[:, ~bq.columns.duplicated()].reindex(index=q.index, columns=q.columns); s_ = lambda v, k: v.rolling(k, min_periods=k // 2).sum(); lg = lambda v: np.log(v.where(v > 0))
H = {"hl_share": P.fact(lg(s_(q, 30)) - lg(s_(bq, 30))), "hl_size": P.fact(lg(s_(q, 30)) - lg(s_(n_, 30)))}
X = facts(U); s14 = sig(14); ok = U & ~np.isnan(s14); Zr = {k: z(v, U) for k, v in H.items()}; X |= {k: np.nan_to_num(v) for k, v in Zr.items()}
cs = [np.log(np.where(P.med1 > 0, P.med1, np.nan)), P.age1.astype(float), vol, fund, mom[14], mom[30]]
def go(F, nm, H_=14):
    n1, g, tn = book(P, sleeves(F, U, H_)); r = pd.Series(n1[m], ix); s = rep(r, nm); log([["big_account_venues", f"{nm}|{H_}", round(s["cagr"], 1), round(s["sh"], 2), round(s["dd"], 1), "", ""]]); return r
if __name__ == "__main__":
    print("rank corr with volume, age, vol, funding, mom14, mom30", {k: [round(float(pd.DataFrame({"a": v[ok], "b": np.nan_to_num(z(c, U))[ok]}).corr().iloc[0, 1]), 2) for c in cs] for k, v in X.items()}); print("facts among themselves", pd.DataFrame({k: v[ok] for k, v in X.items()}).corr().round(2).to_string())
    R = {}
    for k in H: R[k] = go(H[k], k); go(resid(H[k], cs), f"  {k} less size, age, vol, fund, mom")
    R["both"] = go(np.where(U & ~np.isnan(H["hl_share"]), X["hl_share"] + X["hl_size"], np.nan), "both Hyperliquid facts"); go(resid(np.where(U & ~np.isnan(H["hl_share"]), X["hl_share"] + X["hl_size"], np.nan), cs), "  both, less the controls")
    R["gate4"] = go(np.where(ok, sum(X[k] for k in ("forced", "per_head", "oi_vol", "fade_crowd")), np.nan), "Gate four"); go(resid(np.where(ok, sum(X[k] for k in ("forced", "per_head", "oi_vol", "fade_crowd")), np.nan), cs), "  Gate four, less the controls")
    R["six"] = go(np.where(ok, sum(X[k] for k in X), np.nan), "Gate four + Hyperliquid two"); go(np.where(ok, sum(X[k] for k in X if k != "oi_vol"), np.nan), "  the same without oi_vol"); go(np.where(ok, X["forced"] + X["fade_crowd"] + X["hl_share"] + X["hl_size"], np.nan), "forced + fade + Hyperliquid two")
    print(pd.DataFrame(R).corr().round(2).to_string())
