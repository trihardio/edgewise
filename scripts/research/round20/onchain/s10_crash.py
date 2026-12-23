"""A warning before big falls. Events: BTC (or the alt basket) falls X% within 10 days. For every chain figure, extreme days (top or bottom tenth of the last two years): how often does a fall follow, against
all days in the same trend state, judged event by event? Rolling use: each year take the warnings with the best record so far, sell for 10 days when they ring, on top of trend."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from lib import D, LAG, st, yr, log
from sig import load, stable
b, e = load("btc"), load("eth"); L = np.log; s = stable().reindex(b.index); X = {}
for n, f in (("btc", b), ("eth", e)):
    f = f.reindex(b.index); p = f.PriceUSD
    for k in ("AdrActCnt", "TxCnt", "FeeTotNtv", "FlowInExNtv", "FlowOutExNtv", "HashRate", "volume_reported_spot_usd_1d", "TxTfrCnt"):
        if k in f and f[k].notna().sum() > 700:
            for w in (1, 7): X[f"{n}_{k}_{w}v90"] = L(f[k].where(f[k] > 0).rolling(w).mean() / f[k].where(f[k] > 0).rolling(90, min_periods=60).mean())
    nf = (f.FlowInExNtv - f.FlowOutExNtv) / f.SplyCur
    for w in (1, 3, 7, 30): X[f"{n}_netflow{w}"] = nf.rolling(w).sum()
    X[f"{n}_mvrv"] = f.CapMVRVCur; X[f"{n}_mvrv_x90"] = L(f.CapMVRVCur / f.CapMVRVCur.rolling(90).mean()); X[f"{n}_real_g30"] = L(f.CapMrktCurUSD / f.CapMVRVCur).diff(30); X[f"{n}_px_g30"] = L(p).diff(30); X[f"{n}_px_g3"] = L(p).diff(3); X[f"{n}_vol7"] = L(p).diff().rolling(7).std(); X[f"{n}_vol30"] = L(p).diff().rolling(30).std()
for c in ("all", "USDT", "USDC", "DAI"):
    for w in (3, 7, 30): X[f"stable_{c}_g{w}"] = L(s[c].where(s[c] > 0)).diff(w)
X["usdt_share_g7"] = (s.USDT / s["all"]).diff(7); X["ethbtc_g30"] = L(e.PriceUSD.reindex(b.index) / b.PriceUSD).diff(30); X = pd.DataFrame(X)["2017-06":]; ctl = [k for k in X if "_px_" in k or "_vol" in k and "volume" not in k or k == "ethbtc_g30"]
rk = X.rolling(730, min_periods=300).rank(pct=True); W = {}
for k in X: W[k + " high"] = rk[k] > .9; W[k + " low"] = rk[k] < .1
W = pd.DataFrame(W).shift(LAG).reindex(X.index).fillna(False).astype(bool)["2018-06":]; p = b.PriceUSD.reindex(W.index); r = p.pct_change().fillna(0); tr = (sum((b.PriceUSD > b.PriceUSD.rolling(n).mean()) * 1. for n in (50, 100, 150, 200)) / 4).shift(1).reindex(W.index)
fut = pd.concat([p.shift(-j) for j in range(1, 11)], axis=1).min(axis=1) / p - 1; fut = fut.shift(1)                                                    # worst close in the 10 days that a position of this day label lives through
for X_ in (-.10, -.15):
    hit = fut < X_; ev = (hit & ~hit.shift(1, fill_value=False)); g = pd.Series(np.cumsum(~hit & hit.shift(1, fill_value=False)), W.index); print(f"fall {X_:.0%} in 10 days: {hit.mean():.0%} of days, {ev.sum()} spells, in trend>=.5 {hit[tr >= .5].mean():.0%}")
    rows = []
    for k in W:
        w = W[k] & (tr >= .5); n = int((w & ~w.rolling(10).max().shift(1).fillna(0).astype(bool)).sum())                                      # separate alarms, 10 days apart
        if n < 8: continue
        a = w & ~w.rolling(10).max().shift(1).fillna(0).astype(bool); rows.append((k, n, hit[a].mean(), hit[w].mean(), hit[w][:"2022"].mean(), hit[w]["2023":].mean(), ((r.rolling(10).sum().shift(-9))[a]).mean() * 100))
    t = pd.DataFrame(rows, columns="alarm alarms fall_per_alarm fall_days to22 from23 ret10".split()).sort_values("fall_per_alarm", ascending=False).round(2); base = hit[tr >= .5].mean(); print("base", round(base, 2), "alarms tested", len(t), "expected best by luck about", round(base + 2.4 * np.sqrt(base * (1 - base) / 15), 2)); print(t.head(9).to_string(index=False)); log(f"crash alarms {X_}", [dict(name=x.alarm, note=f"{x.fall_per_alarm} of {x.alarms}") for x in t.itertuples()])
def run(names, w0=tr): ring = W[names].any(axis=1).rolling(10, min_periods=1).max() if len(names) else pd.Series(0., W.index); w = w0 * (1 - ring); return w
def pn(w): return w * r - .0012 * w.diff().abs().fillna(0)
print("trend", st(pn(tr)["2020":]), yr(pn(tr)["2020":]))
for lab, pool in (("chain alarms", [k for k in W if k.rsplit(" ", 1)[0] not in ctl]), ("price alarms", [k for k in W if k.rsplit(" ", 1)[0] in ctl])):
    for K in (1, 3, 6):
        w = tr * 0
        for Y in range(2020, 2027):
            m = W.index.year < Y; sc = {}
            for k in pool:
                q = W.loc[m, k] & (tr[m] >= .5)
                if q.sum() >= 15: sc[k] = (r[m].where(q.rolling(10, min_periods=1).max() > 0, 0) * tr[m]).sum()                                    # money lost while the alarm was on: the lower the better
            top = sorted(sc, key=sc.get)[:K]; w[W.index.year == Y] = run(top)[W.index.year == Y]
            if K == 3: print("  ", Y, top)
        x = pn(w)["2020":]; print(lab, K, st(x), yr(x)); log("crash alarms rolling", [dict(name=f"{lab} {K}", **st(x))])
