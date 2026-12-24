"""Real positions: farm-supplier shares on grain exports (rule chosen each January), alone and beside the grain futures book."""
from fert import *
from roll import scale as _s, yearly, nobest
import re
FAM = ["fert3", "fert_wide", "machines", "chem"]; R = pd.concat({b: bs(*BK[b])["x"] for b in FAM}, axis=1); R = R.where(R.abs() < .5); CO = pd.DataFrame(.0016, SD, FAM); HO = pd.DataFrame(.01 / 252, SD, FAM); BETA = {}
for b in FAM: m = RA.SPY; x = RA[[n for n in BK[b][0] if n in RA]].mean(axis=1); BETA[b] = (x.rolling(250, min_periods=120).cov(m) / m.rolling(250, min_periods=120).var()).shift(1).clip(0, 2.5)
BETA = pd.DataFrame(BETA)
def versions(lag=2):
    V = {}
    for b in FAM:
        for s, f in SG.items():
            r = R[[b]]; W = size(f.where(R[b].notna()).rename(b).to_frame(), ret=r); V[(b, s)] = (W.fillna(0), run(W, k=2., ret=r, cost=CO[[b]], hold=HO[[b]]))
    return V
def pick(V, share=1/3, month=1, first=2000, roll=0):
    Y2 = pd.DataFrame({k: v[1] for k, v in V.items()}); Y2 = Y2.where(Y2 != 0); O = pd.DataFrame(0., SD, FAM); pk = {}
    for yr in range(first, 2027):
        a = pd.Timestamp(yr, month, 1); z = Y2[:a - pd.Timedelta(days=4)]; s = (z.mean() / z.std() * ANN)[z.count() > 850]; g = s[s > 0].nlargest(int(np.ceil(len(s) * share))).index if len(s) else []; pk[yr] = list(g); t = (SD >= a) & (SD < a + pd.DateOffset(years=1))
        for k in g: O.loc[t, k[0]] += V[k][0].loc[t, k[0]].to_numpy() / len(g)
    return O, pk
def fit(O, target=.10, cap=1.):
    v = (run(O, k=0, ret=R, cost=CO).rolling(60, min_periods=30).std() * ANN).clip(lower=.01); q = O.mul((target / v).clip(upper=4), axis=0); g = (q.abs() * (1 + BETA)).sum(axis=1); return q.mul((cap / g).clip(upper=1).where(g > 0, 0), axis=0).fillna(0)
def pay(q, k=1., lag=2): return run(q, k=k, lag=lag, ret=R, cost=CO, hold=HO)
def say(nm, y, y2=None, gross=None):
    L = live(y); print(f"{nm}: {stat(L)} 2x {sr(y2[L.index[0]:]) if y2 is not None else np.nan:.2f} no best year {nobest(L):.2f} | to09 {sr(L[:'2009']):.2f} 10-17 {sr(L['2010':'2017']):.2f} 18-26 {sr(L['2018':]):.2f} 23-26 {sr(L['2023':]):.2f} fresh {100 * ((1 + L['2025-07-15':]).prod() - 1):.1f}% gross {gross if gross is None else round(gross, 2)}\n   {yearly(L)}", flush=True); return L
if __name__ == "__main__":
    V = versions(); O, pk = pick(V); q = fit(O); y = pay(q); L = say("FARM SUPPLIERS best third, at most 1x with the hedge", y, pay(q, 2.), (q.abs() * (1 + BETA)).sum(axis=1)["2001":].mean()); L.rename("ret").rename_axis("date").to_csv(H / "returns_farm_suppliers.csv"); q.to_parquet(D / "farm_w.parquet")
    print({k: [str(x) for x in pk[k]][:4] for k in (2001, 2010, 2020, 2026)})
    for nm, a in (("best tenth", dict(share=.1)), ("all", dict(share=1.))): z = fit(pick(V, **a)[0]); say(nm, pay(z), pay(z, 2.))
    print("by month of the yearly choice", [round(sr(live(pay(fit(pick(V, month=m)[0])))), 2) for m in range(1, 13)]); print("filled later", {l - 2: round(sr(live(pay(q, lag=l))), 2) for l in (3, 7, 12, 22)})
    print("sized once a week", [round(sr(live(pay(q.where(pd.Series(SD.dayofweek == d, SD), axis=0).ffill(limit=8).fillna(0)))), 2) for d in range(5)])
    print("long side only", round(sr(live(pay(q.clip(lower=0)))), 2), "short side only", round(sr(live(pay(q.clip(upper=0)))), 2), "always long the baskets", round(sr(pay(fit(R.notna().astype(float) * .1))["2001":]), 2))
    rng = np.random.default_rng(11); sh = []
    for i in range(100):
        k = int(rng.integers(400, len(SD) - 400)); VV = {}
        for (b, s), _ in list(V.items())[i % 2::2]: W = size(pd.Series(np.roll(SG[s].to_numpy(), k), SD).where(R[b].notna()).rename(b).to_frame(), ret=R[[b]]); VV[(b, s)] = (W.fillna(0), run(W, k=2., ret=R[[b]], cost=CO[[b]], hold=HO[[b]]))
        sh.append(sr(live(pay(fit(pick(VV)[0])))))
    print("whole procedure on shifted signals, 100 times 50/95/100%", np.round(np.nanpercentile(sh, [50, 95, 100]), 2))
    tr = lambda i, n: unit((R0.reindex(DAYS)[i] / (vol(R0.reindex(DAYS)[i]).shift(1) / ANN)).rolling(n, min_periods=int(.8 * n)).sum()).reindex(SD).ffill(limit=5); print("corn price trend on fertilizer instead", {n: round(sr(live(go(tr("CORN", n), R[["fert3"]].set_axis(["x"], axis=1)))), 2) for n in (21, 63, 126, 252)}, "on machines", {n: round(sr(live(go(tr("CORN", n), R[["machines"]].set_axis(["x"], axis=1)))), 2) for n in (63, 126, 252)})
    G = pd.read_parquet(D / "book_w.parquet"); gy, gy2 = run(G), run(G, k=2.); A = pd.concat({"grain": gy, "farm": y}, axis=1).dropna()["2000":]; print("grain futures with farm shares: correlation", round(A.grain.corr(A.farm), 2), "monthly", round(A.resample("ME").sum().corr().iloc[0, 1], 2))
    gw = G.reindex(SD).ffill(limit=3).fillna(0); f = pd.concat([gw.abs().sum(axis=1) * .75 + (q.abs() * (1 + BETA)).sum(axis=1) * .75], axis=1)[0]; c = (1 / f).clip(upper=1); GG, QQ = gw.mul(.75 * c, axis=0), q.mul(.75 * c, axis=0)      # three quarters of each, never above 1x together
    rr = R0.reindex(SD); fc, fh = futcost(GG.columns); fc, fh = fc.reindex(SD).ffill(), fh.reindex(SD).ffill(); cb = lambda k: run(GG, k=k, ret=rr, cost=fc, hold=fh) + pay(QQ, k); Z = say("BOTH, at most 1x", cb(1.), cb(2.), (GG.abs().sum(axis=1) + (QQ.abs() * (1 + BETA)).sum(axis=1))["2001":].mean()); Z.rename("ret").rename_axis("date").to_csv(H / "returns_grain_chain.csv"); Z0 = Z["2001":]; print("both from 2001:", stat(Z0), "t", round(Z0.mean() / Z0.std() * np.sqrt(len(Z0)), 1))
    lo = lambda m: GG * m; 
    for m in (2, 3): zz = run(GG * m, ret=rr, cost=fc, hold=fh) + pay(QQ * m); say(f"both at {m}x", zz)
