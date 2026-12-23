"""Attacks on both claims, run on my own chain (data/chain_1_1_past.pkl). stress.py <part>"""
from chain import *
o = inputs(); Q = pd.read_pickle(W / "data/chain_1_1_past.pkl"); s, w, (b, hc, z) = Q["s"], Q["w"], Q["parts"]; ix = b.index; win = window(ix); part = sys.argv[1]
f = lambda x: {k: float(v) for k, v in stats(x).items()}
def show(n, x): print(f"{n:52}", f(x["2006":]), "2016 on", f(x["2016":])["cagr"], "2023 on", f(x["2023":])["cagr"], flush=True)
FIX = dict(tilt=.01, warn="five", fc="mean3", zmode="past")
def both(n, S, cost=None, r=None, K=10, **k):
    r = o["r"] if r is None else r; b, h, *_ = slots(S, r, o["cost"] if cost is None else cost, K, **k); q = size(b, delay=k.get("delay", 1)); m = k.get("charge", 1.0); show(n + ", shield", money(b, h, o["bill"], q, charge=m)[0]); show(n + ", winter 2x", money(b, h, o["bill"], q, 2, window(b.index), charge=m)[0])
if part == "basic":
    show("my chain shield", s); show("my chain winter", w)
    for n, x in (("shield", s), ("winter", w)): y = (1 + x).groupby(x.index.year).prod() - 1; show(f"  {n} without best year {y.idxmax()}", x[x.index.year != y.idxmax()])
    S = score(o, **FIX); both("fixed version", S); both("fixed, 2x costs", S, charge=2.0); both("fixed, one more day late", S, delay=2); both("fixed, signal two sessions late", S, delay=3)
    top = o["r"].columns; bb, h, H, V, log = slots(S, o["r"], o["cost"]); own = np.zeros(len(top)); R0 = np.nan_to_num(o["r"].reindex(bb.index).to_numpy())
    for k in range(10): np.add.at(own, H[:-1, k][H[:-1, k] >= 0], (V[:-1, k] * R0[1:][np.arange(len(H) - 1), H[:-1, k]])[H[:-1, k] >= 0])
    best = np.argsort(-own)[:10]; print("ten best funds", list(top[best])); X = S.copy(); X[top[best]] = np.nan; both("without the ten best funds", X)
    both("daily fund moves capped at 5%", S, r=o["r"].clip(-.05, .05))
if part == "winter":
    yr = np.where(ix.month == 12, ix.year + 1, ix.year); a, bill = Q["s"].reindex(ix).fillna(Q["A"].mean(axis=1)), o["bill"].reindex(ix); g = lambda x: (1 + x[win]).groupby(yr[win]).prod() - 1
    m = o["r"].where(o["elig"].shift(1, fill_value=False)).mean(axis=1); spy = o["spy"].pct_change(fill_method=None); t = lambda v: (round(100 * float(v.mean()), 2), "t", round(float(v.mean() / v.std() * len(v) ** .5), 1), f"{int((v > 0).sum())} of {len(v)} up")
    print("15 Dec to 15 Feb, by winter:"); G = pd.DataFrame(dict(shield=g(a), avgfund=g(m.reindex(ix)), spy=g(spy.reindex(ix)), bill=g(bill))); print((100 * G).round(1).T.to_string())
    for c in ("shield", "avgfund", "spy"): print(c, "over bills", t((G[c] - G.bill).dropna()), "| last ten", t((G[c] - G.bill).dropna().iloc[-10:]))
    X = np.c_[np.ones(win.sum()), spy.reindex(ix)[win], spy.shift(1).reindex(ix)[win]]; y = (a - bill)[win].to_numpy(); ok = np.isfinite(X).all(1) & np.isfinite(y); B, *_ = np.linalg.lstsq(X[ok], y[ok], rcond=None); e = y[ok] - X[ok] @ B; se = np.sqrt(e.var() * np.linalg.inv(X[ok].T @ X[ok])[0, 0])
    print("winter gain after SPY: %.1f%% a winter, t %.1f, betas %s" % (100 * B[0] * win.sum() / G.shape[0], B[0] / se, B[1:].round(2)))
    m0 = m["1999-11":"2002-12"]; print("average fund, winters before the book starts", {y: round(100 * float((1 + m0[window(m0.index) & (np.where(m0.index.month == 12, m0.index.year + 1, m0.index.year) == y)]).prod() - 1), 1) for y in (2000, 2001, 2002)})
    print("same 2x stretch started at other dates (63 calendar days):"); d = ix.dayofyear.to_numpy(); out = {}
    for k in range(0, 365, 15): on = ((d - 1 - k) % 365) < 63; out[str(pd.Timestamp(2025, 1, 1) + pd.Timedelta(days=k))[5:10]] = f(money(b, hc, o["bill"], z, 2, on)[0]["2006":])
    print(pd.DataFrame(out).T.to_string())
    show("2x all year", money(b, hc, o["bill"], z, 2, np.ones(len(ix), bool))[0]); show("1.3x all year", money(b, hc, o["bill"], z, 1.3, np.ones(len(ix), bool))[0])
    for sp in (.03, .05): show(f"winter 2x, borrowing at bills + {sp:.0%}", money(b, hc, o["bill"], z, 2, win, spread=sp)[0])
    for ac in (.005, .01): show(f"winter 2x, added part costs {ac:.2%} a side", money(b, hc, o["bill"], z, 2, win, addcost=ac)[0])
    v, L = money(b, hc, o["bill"], z, 2, win); q = v[win]; e = q.groupby(yr[win]).apply(lambda x: ((1 + x).cumprod() / (1 + x).cumprod().cummax() - 1).min()); print("worst fall inside a window at 2x", (100 * e).round(1).nsmallest(5).to_dict(), "largest borrowing", float(L.max())); print("largest size outside window", float(z.max()), "share of days in window", round(float(win.mean()), 3))
if part == "blind":
    d = ix.dayofyear.to_numpy(); B = {}; g = lambda x: np.log1p(x).mean()
    for n in (30, 46, 63):
        for k in range(0, 365, 15): B[(n, k)] = money(b, hc, o["bill"], z, 2, ((d - 1 - k) % 365) < n)[0]
    B[(0, 0)] = money(b, hc, o["bill"], z)[0]; B = pd.DataFrame(B)
    for ns in ((46,), (63,), (30, 46, 63)):
        A = B[[c for c in B if c[0] in ns + (0,)]]; pk = {y: g(A[A.index.year < y]).idxmax() for y in range(2006, 2027)}; show(f"any stretch of {ns} days, chosen on past years", pd.concat([A[pk[y]][A.index.year == y] for y in pk])); print("   ", {y: (k[0], str(pd.Timestamp(2025, 1, 1) + pd.Timedelta(days=k[1]))[5:10]) for y, k in pk.items() if y % 2 == 0})
    A = Q["W2"]; print("all 48 window versions 2006 on: % a year quartiles", (100 * ((1 + A["2006":]).prod() ** (252 / len(A["2006":])) - 1)).describe()[["min", "25%", "50%", "75%", "max"]].round(1).to_list())
if part == "luck":
    rng = np.random.default_rng(7); S = score(o, **FIX); X = S.to_numpy(); E = o["elig"].to_numpy(); r1, r2 = [], []
    for i in range(20):                                   # same rule, same costs, forecasts handed to the wrong funds
        Y = pd.DataFrame(np.where(E, X[:, rng.permutation(X.shape[1])], np.nan), S.index, S.columns); bb, h, *_ = slots(Y, o["r"], o["cost"]); q = size(bb); r1.append(f(money(bb, h, o["bill"], q)[0]["2006":])["cagr"]); r2.append(f(money(bb, h, o["bill"], q, 2, window(bb.index))[0]["2006":])["cagr"])
    print("shuffled forecasts, 20 runs: shield median, best", np.median(r1), max(r1), "| winter", np.median(r2), max(r2)); r1, r2 = [], []
    qx = S.index.to_period("Q"); chg = np.r_[True, qx[1:] != qx[:-1]].cumsum()
    for i in range(20):                                   # ten random funds held a quarter
        Z = rng.random((chg.max() + 1, X.shape[1]))[chg]; Y = pd.DataFrame(np.where(E, Z, np.nan), S.index, S.columns); bb, h, *_ = slots(Y, o["r"], o["cost"], lam=0); q = size(bb); r1.append(f(money(bb, h, o["bill"], q)[0]["2006":])["cagr"]); r2.append(f(money(bb, h, o["bill"], q, 2, window(bb.index))[0]["2006":])["cagr"])
    print("ten random funds a quarter: shield median, best", np.median(r1), max(r1), "| winter", np.median(r2), max(r2))
    m = o["r"].where(o["elig"].shift(1, fill_value=False)).mean(axis=1).fillna(0)["2003":]; h = pd.Series(.0019, m.index); q = size(m); show("average fund, same sizing", money(m, h, o["bill"], q)[0]); show("average fund, same sizing, winter 2x", money(m, h, o["bill"], q, 2, window(m.index))[0]); sp = o["spy"].pct_change(fill_method=None)["2003":]; show("SPY buy and hold", sp)
    for n, x in (("shield", s), ("winter", w)): k = float(x["2006":].std() / sp["2006":].std()); show(f"SPY at the {n}'s volatility", k * sp + (1 - k) * o["bill"].reindex(sp.index))
if part == "real":
    d = load(); h, l, c = np.log(d["high"]), np.log(d["low"]), np.log(d["close"]); eta = (h + l) / 2; x = np.sqrt((4 * (c - eta) * (c - eta.shift(-1))).shift(1).clip(lower=0)).rolling(250, min_periods=60).mean(); hi = .0005 + np.maximum(x, .01 / d["close"]).clip(upper=.02) / 2; S = score(o, **FIX)
    print("held-fund cost a side, lab style against harsher", round(float(o["cost"].where(o["elig"]).stack().median()), 5), round(float(hi.where(o["elig"]).stack().median()), 5)); both("harsher spread estimate", S, cost=hi)
    bb, hc_, H, V, log = slots(S, o["r"], o["cost"]); dv = np.nan_to_num(o["div"].reindex(bb.index).to_numpy()); y = np.r_[0, (V[:-1] * np.take_along_axis(dv[1:], H[:-1], 1) * (H[:-1] >= 0)).sum(1)]; q = size(bb); v, L = money(bb, hc_, o["bill"], q); u, L2 = money(bb, hc_, o["bill"], q, 2, window(bb.index)); print("dividend yield of the funds held", round(252 * 100 * y[bb.index >= "2006"].mean(), 2), "% a year; in the window", round(252 * 100 * y[window(bb.index)].mean(), 2))
    for t in (.15, .30): show(f"shield, dividends taxed {t:.0%}", v - t * L.shift(1).fillna(0) * y); show(f"winter, dividends taxed {t:.0%}", u - t * L2.shift(1).fillna(0) * y)
    tr = [(bb.index[0].year, 0)]; dt = o["r"].index; usd = np.array([o["usd"].iat[t - 1, j] for t, k, a, j in log]); vol = d["volume"].to_numpy(); print("entries", len(log), "on zero-volume days", int(sum(vol[t, j] == 0 for t, k, a, j in log)), "median dollar volume", round(float(np.nanmedian(usd)) / 1e6, 2), "m, lowest tenth", round(float(np.nanquantile(usd, .1)) / 1e6, 2)); print("swaps a year", round(len(log) / 24), "largest slot weight", round(float(V.max()), 2))
    big = o["div"].reindex(bb.index); held = np.zeros(big.shape, bool); np.put_along_axis(held[1:], np.maximum(H[:-1], 0), True, 1); a = o["r"].reindex(bb.index); mk = a.where(o["elig"].reindex(bb.index)).mean(axis=1); g = (big > .03) & held; ex = a.sub(mk, axis=0).where(g).stack().dropna(); print("held days with a dividend over 3%:", len(ex), "mean excess return that day %.2f%%, median %.2f%%" % (100 * ex.mean(), 100 * ex.median())); print((100 * ex.nlargest(5)).round(1).to_dict())
    R2 = a.where(~((big > .03) & (a.sub(mk, axis=0) > .02)), mk, axis=0); full = o["r"].copy(); full.loc[R2.index] = R2; both("dividend days over 3% that jump set to the average fund", S, r=full)
    k = np.zeros(len(bb)); on = (bb.index >= "2007-07-01") & (bb.index < "2009-01-01"); k[on] = np.log(1 - .4 * .6) / on.sum(); x = np.expm1(np.log1p(bb) + k); show("four of ten slots lose 60% in 2007-08, shield", money(x, hc_, o["bill"], size(x))[0]); show("four of ten slots lose 60% in 2007-08, winter", money(x, hc_, o["bill"], size(x), 2, window(x.index))[0])
