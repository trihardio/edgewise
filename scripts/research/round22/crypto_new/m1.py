"""All-Gate composites: forced side, money per head, open interest for the volume, crowd ratio. Plain averages, no fitted weights."""
from g2 import *
from f1 import rep
LU, SU = pv("long_users"), pv("short_users"); T = (LU + SU).where(lambda v: v > 20); OI = O.where(O > 1e4); lv = np.log(np.where(P.med1 > 0, P.med1, np.nan)); m = P.idx >= pd.Timestamp("2023-11-01")
def sig(n): o = O.rolling(n, min_periods=1).mean().where(lambda v: v > 1e4); return -P.fact((L.rolling(n, min_periods=n // 2).sum() - S.rolling(n, min_periods=n // 2).sum()) / o)
X = {"forced": sum(np.nan_to_num(z(sig(n))) for n in (7, 14, 30)) / 3, "per_head": np.nan_to_num(z(P.fact(np.log(OI / T).rolling(5, min_periods=1).mean()))), "oi_vol": np.nan_to_num(z(P.fact(np.log(OI).rolling(5, min_periods=1).mean()) - lv)), "fade_crowd": -np.nan_to_num(z(P.fact(np.log((LU / SU).where((LU > 10) & (SU > 10))).rolling(5, min_periods=1).mean())))}
ok = U & ~np.isnan(sig(14)); Y = {}
if __name__ == "__main__":
    print("rank corr between facts", pd.DataFrame({k: v[ok] for k, v in X.items()}).corr().round(2).to_dict())
    for nm, ks in (("forced", ["forced"]), ("per_head", ["per_head"]), ("oi_vol", ["oi_vol"]), ("fade_crowd", ["fade_crowd"]), ("forced+per_head+oi_vol", ["forced", "per_head", "oi_vol"]), ("forced+fade_crowd", ["forced", "fade_crowd"]), ("all four", list(X))):
        F = np.where(ok, sum(X[k] for k in ks), np.nan)
        for H in (7, 14, 28):
            n1, g, tn = book(P, sleeves(F, U, H)); Y[nm, H] = pd.Series(n1[m], P.idx[m]); s = rep(Y[nm, H], f"{nm} H{H}"); log([["gate_composites", f"{nm}|{H}", round(s["cagr"], 1), round(s["sh"], 2), round(s["dd"], 1), "", ""]])
    pd.DataFrame({f"{a}|{b}": v for (a, b), v in Y.items()}).to_parquet(D / "m1.parquet"); print(pd.DataFrame({a: v for (a, b), v in Y.items() if b == 14}).corr().round(2).to_string())
