"""One clock from the money in all stock leveraged funds (speculation sentiment, Davies 2022) on SPY and QQQ at the next open. Published sample 2006-2019, fresh 2020-26."""
from roll import *
def run(s, tgt="SPX", hold=5): w = pd.DataFrame({tgt: s.clip(-1, 1).rolling(hold, min_periods=1).mean()}).fillna(0); return pnl(w)
six = dict(SSO=1, SDS=-1, QLD=1, QID=-1, DDM=1, DXD=-1); n_, a_ = wide(); shr = (a_ / n_)[list(six)].pct_change(fill_method=None).clip(-.5, .5); ssi6 = (shr * pd.Series(six)).sum(axis=1).reindex(IX)
mo = ssi6.resample("ME").sum().loc["2006-07":]; mr = O.SPX.shift(-1).resample("ME").last().pct_change().shift(-1).reindex(mo.index)
for a, b in (("2006-07", "2019-12"), ("2020-01", "2026-11"), ("2006-07", "2026-11")): x = mo[a:b]; k = pd.concat([mr[a:b], x / mo.std()], axis=1).dropna(); print("Davies monthly", a, b, "next month SPY per 1 sd: %.2f%%, t %.1f, n %d" % (100 * np.cov(k.iloc[:, 0], k.iloc[:, 1])[0, 1] / k.iloc[:, 1].var(), k.corr().iloc[0, 1] * ((len(k) - 2) / (1 - k.corr().iloc[0, 1] ** 2)) ** .5, len(k)))
sig_ = {"ssi6": ssi6}; stk = SEC + IDX + CTY
for nm, cols in (("index", IDX), ("sector", SEC), ("country", CTY), ("stock", stk)): sig_["ew " + nm] = None; sig_["usd " + nm] = None
rows = []; keep = {}
for nm in sig_:
    for n in (5, 10, 20, 40, 60):
        if nm == "ssi6": z = zz(ssi6.rolling(n).sum())
        else:
            how, g = nm.split(); cols = dict(index=IDX, sector=SEC, country=CTY, stock=stk)[g]
            z = sig("flow", n)[cols].mean(axis=1) if how == "ew" else zz(P["flow"][cols].rolling(n).sum().sum(axis=1) / G[cols].shift(n).sum(axis=1))
            if how == "ew": z = z / z.rolling(250, min_periods=120).std()
        for dm in (0, 1):
            s = -(z - z.rolling(500, min_periods=120).mean() * dm); r_, t_ = run(s); r_ = r_["2008":"2026-12-18"]; keep[nm, n, dm] = r_; b = oo.SPX.reindex(r_.index); rows.append((nm, n, dm, st(r_[:"2016"])["sharpe"], st(r_["2017":])["sharpe"], st(r_)["cagr"], st(r_)["dd"], *nw(r_, b), *nw(r_["2017":], b["2017":])[:2], round(s.clip(-1, 1).mean(), 2), round(t_.mean() * 252)))
t = pd.DataFrame(rows, columns="sig n dm sh1 sh2 cagr dd alpha t beta a17 t17 avgpos turn".split()); t.to_csv(D / "agg.csv", index=False); print(t.to_string(index=False)); pd.DataFrame(keep).to_pickle(D / "agg.pkl")
