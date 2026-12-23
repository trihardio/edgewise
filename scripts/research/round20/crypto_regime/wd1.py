"""The seller entered on every weekday (nearest Friday expiry 4 to 10 days out), smile from trades printed 05:00-11:00, filled 12:00 UTC. Lab engine, its costs."""
import op4
from olib import *
import teng
sys.modules["lib"] = cl
from sl1 import state_all, KEY, ws, wlog
ST = state_all(); KS = {"IB": "IB50/10", "IC": "IC30/10", "PS": "-PS30/10"}; TAU = {4: 7, 5: 6, 6: 5, 0: 4, 1: 10, 2: 9, 3: 8}; NMD = "Mon Tue Wed Thu Fri Sat Sun".split()
f = DD / "wd1.pkl"
if not f.exists():
    U = {}
    for cm in (1., 2.):
        for c in ("BTC", "ETH"):
            A = teng.tp(c); C = A.C; o = pd.read_parquet(S.H / f"data/smile_{c}.parquet"); dow = C.ix.day_of_week.to_numpy()
            for r in o[o.kind == "m"].itertuples():
                if dow[r.day] != 4 and (r.day, r.day + r.tau) not in A.e: A.e[(r.day, r.day + r.tau)] = (r.a0, r.a, r.b, r.cc, r.bs, r.n)
            dv = DV(SG[c]).to_numpy(); ix = C.ix.tz_localize(None).normalize()
            for d in range(7):
                days = np.where((dow == d) & (ix >= "2019-07-01"))[0]
                for s in KS:
                    u = np.zeros((len(days), len(ix)), np.float32); ok = 0
                    for j, i in enumerate(days):
                        x = teng.tpath(c, i, TAU[d], STR[KS[s]], None, False, cm, cm)
                        if x is not None: u[j, i + 1:i + 1 + len(x)] = x; ok += 1
                    U[cm, c, d, s] = (days, u); 
                if cm == 1: print(c, NMD[d], len(days), "priced", ok)
            U[c] = (ix, dv)
    pd.to_pickle(U, f)
U = pd.read_pickle(f)
def bk1(d, s, key=">.5", how="both", cm=1.):
    o = 0
    for c in ("BTC", "ETH"):
        ix, dv = U[c]; days, u = U[cm, c, d, s]; a, b = np.nan_to_num(KEY[key](np.nan_to_num(dv[days], nan=0))), np.nan_to_num(KEY[key](np.nan_to_num(ST.reindex(ix).to_numpy()[days], nan=0))); w = {"both": np.minimum(a, b), "dvol": a, "always": a * 0 + 1}[how]; o = o + pd.Series(w @ u / 2, ix)
    return o["2019-07":"2026-12-21"]
if __name__ == "__main__":
    al = {}
    for d in range(7):
        x = sum(bk1(d, s) for s in KS) / 3; al[d] = x; log("seller_weekday", f"{NMD[d]} entry, tau {TAU[d]}, both >.5", x); y = sum(bk1(d, s, how="always") for s in KS) / 3; log("seller_weekday", f"   {NMD[d]} always on", y, True); print("      always on Sharpe", round(stat(y)["sr"], 2), "DVOL only", round(stat(sum(bk1(d, s, how="dvol") for s in KS) / 3)["sr"], 2))
    av = sum(al.values()) / 7; log("seller_weekday", "all seven weekdays, 1/7 each", av); print(pd.DataFrame(al).corr().round(2).iloc[4].to_dict()); x2 = sum(bk1(d, s, cm=2.) for d in range(7) for s in KS) / 21; log("seller_weekday", "all seven, 2x costs", x2); log("seller_weekday", "all seven, strict .6", sum(bk1(d, s, ">.6") for d in range(7) for s in KS) / 21); log("seller_weekday", "all seven, soft .25-.75", sum(bk1(d, s, ".25-.75") for d in range(7) for s in KS) / 21); log("seller_weekday", "all seven, always on", sum(bk1(d, s, how="always") for d in range(7) for s in KS) / 21)
    for s in KS: log("seller_weekday", f"all seven, {s}", sum(bk1(d, s) for d in range(7)) / 7)
