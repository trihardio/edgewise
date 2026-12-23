"""Does flow add to momentum, or is it luck? Monthly cross-section regressions of the next 20 and 60 sessions on ranks, flow alone and flow x momentum."""
import numpy as np, pandas as pd, panel, lib
m = panel.load(["O","C","close","traded","lock_up","value","val20","listed","fbuy","fsell","freq"]); val = m["value"].fillna(0); fb = (m["fbuy"]*m["close"]).fillna(0); fs = (m["fsell"]*m["close"]).fillna(0); net = fb-fs
u = (m["val20"] >= 5e9) & m["traded"] & (m["close"] >= 60); r = lambda s: s.where(u).rank(axis=1, pct=True)-.5; mc = m["listed"].ffill()*m["C"]
X = dict(mom60=r(m["C"]/m["C"].shift(60)-1), mom120=r(m["C"]/m["C"].shift(120)-1), f120=r(net.rolling(120).sum()/val.rolling(120).sum()), f60=r(net.rolling(60).sum()/val.rolling(60).sum()), fsh=r((fb+fs).rolling(60).sum()/2/val.rolling(60).sum()), vol=r(m["C"].pct_change(fill_method=None).rolling(60).std()), size=r(mc), rev5=r(m["C"]/m["C"].shift(5)-1)); X["f120xm"] = X["f120"]*X["mom120"]*4; X["f60xm60"] = X["f60"]*X["mom60"]*4
def fm(k, cols, lo="2020-08", hi="2027", win=True):
    f = lib.fwd(m, k); f = f.clip(-.9, 1.0 if win else 5); B = []
    for d in m["C"].index[(m["C"].index >= lo) & (m["C"].index < hi)][::20]:
        y = f.loc[d]; Z = pd.concat([X[c].loc[d] for c in cols], axis=1, keys=cols); ok = y.notna() & Z.notna().all(axis=1)
        if ok.sum() < 60: continue
        A = np.c_[np.ones(ok.sum()), Z[ok].values]; b = np.linalg.lstsq(A, y[ok].values, rcond=None)[0]; B.append(b[1:])
    B = np.array(B); g = max(1, k//20); H = np.array([B[i::g].mean(0) for i in range(g)]).mean(0); se = B.std(0)/np.sqrt(len(B)/g); return H*100, H/se, len(B)
for k in (20, 60):
    for cols in (["mom120"], ["f120"], ["mom120","f120","f120xm"], ["mom60","f60","f60xm60"], ["mom120","f120","f120xm","fsh","vol","size","rev5"]):
        for lo, hi in (("2020-08","2027"), ("2020-08","2023-07"), ("2023-07","2027")):
            b, t, n = fm(k, cols, lo, hi, False); print(k, lo[:4], hi[:4], n, " ".join(f"{c} {x:+.1f}({y:.1f})" for c, x, y in zip(cols, b, t)))
lib.log("map", "s8 cross-section regressions", "2 horizons x 5 feature sets", "see s8")
