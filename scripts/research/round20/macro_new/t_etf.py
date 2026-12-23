"""Country ETFs (dollar returns, dividends in) by the home central bank, real rate, currency value and export prices. Monthly, five start days averaged, 0.05-0.10% a side, borrow 1%."""
from t_fx3 import *; from t_tot import tot; K_ = B.K
E_ = dict(EWZ="BRL", EWW="MXN", ECH="CLP", GXG="COP", EPU="PEN", EZA="ZAR", TUR="TRY", EPOL="PLN", EIS="ILS", EWY="KRW", INDA="INR", EPI="INR", EIDO="IDR", EPHE="PHP", THD="THB", EWM="MYR", FXI="CNY", EWJ="JPY", EWG="EUR", EWU="GBP", EWA="AUD", EWC="CAD", EWL="CHF", EWD="SEK", NORW="NOK", ENZL="NZD")
y = pd.read_parquet(net.D / "yf.parquet"); C = y[[f"{e}|Close" for e in E_ if f"{e}|Close" in y]]; C.columns = [c[:-6] for c in C]; r = C.pct_change(fill_method=None).reindex(days).clip(-.4, .4); r = r.where(C.reindex(days).notna().rolling(120).sum() > 100); E_ = {e: c for e, c in E_.items() if e in r and c in T["carry"]}; r = r[list(E_)]; print(len(E_), "funds, live by year", r.notna().groupby(r.index.year).last().sum(axis=1).loc[[2000, 2005, 2010, 2015, 2026]].to_dict())
mk = r.mean(axis=1); out = []; pr = np.log(C.reindex(days).ffill(limit=3))
Z = {k: pd.DataFrame({e: s * T[k][c] for e, c in E_.items()}) for k, s in dict(carry=1, real=1, hike252=1, hike126=1, reer5y=1, dinfl12=1, dreal252=1, mom12=1).items() if k in T for s in [1]}
Z["export prices 12m"] = pd.DataFrame({e: tot[c].diff(252) if c in tot else np.nan for e, c in E_.items()}); Z["fund 12m less 1m"] = pr.shift(21)[list(E_)] - pr.shift(252)[list(E_)]
Z["cuts (minus hike252)"] = -Z["hike252"]; Z["cheap currency + high real rate"] = rk(Z["reer5y"]) + rk(Z["real"]); Z["cheap + real + export prices"] = rk(Z["reer5y"]) + rk(Z["real"]) + rk(Z["export prices 12m"]); Z["real + fund momentum"] = rk(Z["real"]) + rk(Z["fund 12m less 1m"])
for k, zz in Z.items():
    zz = zz.where(r.notna()); q = rk(zz); q = q.sub(q.mean(axis=1), axis=0).where(zz.notna().sum(axis=1) >= 8); ys, yl = [], []
    for o in range(0, 21, 5):
        kp = pd.Series(np.arange(len(q)) % 21 == o, q.index); w = q.div(q.abs().sum(axis=1), axis=0) * 2; w = w.where(kp, axis=0).ffill(limit=22).shift(2).fillna(0); ys.append((w * r.fillna(0)).sum(axis=1) - w.diff().abs().sum(axis=1) * .001 * K_ - w.clip(upper=0).abs().sum(axis=1) * .01 / 252)
        t = (q.rank(axis=1, ascending=False) <= 5).astype(float); t = t.div(t.sum(axis=1).replace(0, np.nan), axis=0).where(kp, axis=0).ffill(limit=22).shift(2).fillna(0); yl.append((t * r.fillna(0)).sum(axis=1) - t.diff().abs().sum(axis=1) * .001 * K_)
    a, l = pd.concat(ys, axis=1).mean(axis=1), pd.concat(yl, axis=1).mean(axis=1); s0 = q.dropna(how="all").index[0]; a, l, ex = a[s0:], l[s0:], (l - mk)[s0:]; B.log("country_etf", f"{k} long-short", a); B.log("country_etf", f"{k} top 5 less average", ex)
    out.append([k, str(s0)[:4], a.mean() * 25200, B.sr(a), B.sr(a[:"2012"]), B.sr(a["2013":"2019"]), B.sr(a["2020":]), l.mean() * 25200, B.sr(l), ex.mean() * 25200, B.sr(ex)])
print("average of all funds", round(mk["2003":].mean() * 25200, 1), round(B.sr(mk["2003":]), 2)); print(pd.DataFrame(out, columns="signal from LS%yr SR to12 13-19 20-26 top5%yr top5SR excess%yr exSR".split()).round(2).to_string(index=False))
