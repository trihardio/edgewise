from cef_final import *; from cef_hedge import betas
import cef_now
if __name__ == "__main__":
    ALL = B.mean(axis=1)["2006":]; line("ALL 60 cells averaged, no choice made", ALL); print(yrs(ALL)); Z = pd.concat([SPY.rename("s"), AVG.rename("a"), yh.get("TLT", "us").adj.reindex(idx).pct_change().fillna(0).rename("t"), yh.get("HYG", "us").adj.reindex(idx).pct_change().fillna(0).rename("h")], axis=1)
    for a in ("2006", "2016", "2023"): v = ALL[a:].to_numpy(); z = np.c_[np.ones(len(v)), Z.reindex(ALL.index)[a:]]; q_ = np.linalg.lstsq(z, v, rcond=None)[0]; e = v - z @ q_; print(a, "alpha %.1f%% t %.1f" % (q_[0] * 25200, q_[0] / e.std() * len(v) ** .5))
    ex = ALL - AVG.reindex(ALL.index); print("excess over average fund by year", {y: round(100 * v.sum(), 1) for y, v in ex.groupby(ex.index.year)}); print("excess by month", {k: round(100 * v.mean() * 21, 2) for k, v in ex.groupby(ex.index.month)})
    # luck: the real book's swap count and holding pattern on random funds
    x, to, W = book2(S["mix"], 10, 2., ids=True); w = np.stack([v for _, v in W]); st0 = idx.get_loc(W[0][0]); held = w > 0; rng = np.random.default_rng(2); cost = .0005 + SP / 2; L_ = []
    for i in range(200):
        cur, wt, out = [], np.zeros(m), np.zeros(len(idx))
        for t in range(len(W)):
            e = st0 + t; v0 = wt.sum() if wt.sum() > 0 else 1.; wt = wt * (1 + Rr[e]); k = int((held[t] & ~(held[t - 1] if t else np.zeros(m, bool))).sum()); el = np.where(okv[e - 1])[0]; now = np.where(wt > 0)[0]; csh = 0. if len(now) else 1.
            if k:
                drop = rng.choice(now, min(k, len(now)), replace=False) if len(now) >= 10 else []; csh += (wt[drop] * (1 - cost[e - 1, drop])).sum() if len(drop) else 0; wt[drop] = 0; new = rng.choice(np.setdiff1d(el, np.where(wt > 0)[0]), k, replace=False); wt[new] += csh / k * (1 - cost[e - 1, new]); csh = 0
            out[e] = (wt.sum() + csh) / v0 - 1
        L_.append(stat(pd.Series(out, idx)["2006":])[:2])
    L_ = np.array(L_); print("mix/10/2.0 real %.1f%% sr %.2f; random funds with the same number of swaps, 200 runs: median %.1f%%, best %.1f%%, best sr %.2f" % (stat(x["2006":])[1], stat(x["2006":])[0], np.median(L_[:, 1]), L_[:, 1].max(), L_[:, 0].max()))
    be = np.nan_to_num(betas())[:, :, 0]; mu = pd.DataFrame(be, idx, C.columns); eq = mu > .5; bd = mu < .2
    for n, u in (("equity-like funds", ok & eq), ("bond-like funds", ok & bd)): line(n, book2(S["mix"], 10, 2., u=u)[0]["2006":]); print("   their average", "%.1f%% sr %.2f" % stat(r.where(u.shift(2, fill_value=False)).mean(axis=1)["2006":])[:0:-1] if False else [round(float(k), 2) for k in stat(r.where(u.shift(2, fill_value=False)).mean(axis=1)["2006":].fillna(0))], yrs(book2(S["mix"], 10, 2., u=u)[0]["2016":]))
    simple = (F["dev60"] - .2 * q).where(ok); simple = simple.sub(simple.mean(axis=1), axis=0) * .25; line("fixed formula, no learning (dev60 + disc/5), K10", book2(simple, 10, 2.)[0]["2006":])
    thin = (usd > 1e5) & (usd <= 5e5) & q.notna() & (q.rolling(250, min_periods=120).count() >= 120); X0 = cef_now.flat(cef_now.live_feats(), ok); s_ = r.rolling(10).sum().shift(-11).where(ok); W_ = cef_now.fit(X0, s_.sub(s_.mean(axis=1), axis=0), range(2006, 2027)); Sx = cef_now.score(cef_now.flat(cef_now.live_feats(), thin), W_); K_.s0 = idx.searchsorted(pd.Timestamp("2005-12-30"))
    line("FRESH: thin funds $0.1m-0.5m a day, never looked at", book2(Sx, 10, 2., u=thin)[0]["2006":]); print("   their average", [round(float(k), 2) for k in stat(r.where(thin.shift(2, fill_value=False)).mean(axis=1)["2006":].fillna(0))], "funds", thin.sum(axis=1)["2006":].mean().round()); print(yrs(book2(Sx, 10, 2., u=thin)[0]["2006":]))
    print("Dec 2026 to the 21st: all cells %.1f%%, average fund %.1f%%, SPY %.1f%%" % tuple(100 * ((1 + v["2026-12"]).prod() - 1) for v in (ALL, AVG, SPY)))
    pd.DataFrame({"date": ALL.index.date, "ret": ALL.round(6).to_numpy()}).to_csv("returns_discount_snapback_all.csv", index=False)
