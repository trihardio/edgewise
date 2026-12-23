"""Library of on/off states (1 = be in IDX), each NaN before its data starts. Written before any result except the seven baselines in t0.py."""
from rg import *


def states(F, Y, idx):
    X = F.X; r = X.pct_change(); o = {}; ma = lambda s, n: s.rolling(n, min_periods=int(.9 * n)).mean(); ch = lambda s, n: s / s.shift(n) - 1
    def put(k, c, s): o[k] = c.astype(float).where(s.notna())                       # c = condition, s = the series that must exist
    def hyst(s, hi, lo):                                                            # on above hi, off below lo, else keep
        z = pd.Series(np.where(s > hi, 1., np.where(s < lo, 0., np.nan)), idx).ffill(); return z.where(s.notna())
    def trend(tag, s, good=1, ns=(20, 50, 100, 200), hs=(20, 60, 120)):
        s = s.ffill(limit=5)
        for n in ns: put(f"{tag}>ma{n}", good * (s - ma(s, n)) > 0, ma(s, n))
        for n in hs: put(f"{tag}>ch{n}", good * (s - s.shift(n)) > 0, s.shift(n))
        put(f"{tag}>ma20/100", good * (ma(s, 20) - ma(s, 100)) > 0, ma(s, 100)); put(f"{tag}>ma50/200", good * (ma(s, 50) - ma(s, 200)) > 0, ma(s, 200))
    # A local price
    trend("X", X); trend("X", X, ns=(10, 30, 150, 250), hs=(10, 40, 180, 250)); ew = (1 + F.ewl.fillna(0)).cumprod(); trend("EW", ew); trend("EWa", (1 + F.ewa.fillna(0)).cumprod()); trend("LQ", Y["_JKLQ45"])
    for n, m in ((20, 10), (50, 20), (50, 50), (100, 50), (200, 100)):
        h, l = X.rolling(n).max().shift(1), X.rolling(m).min().shift(1); z = pd.Series(np.where(X > h, 1., np.where(X < l, 0., np.nan)), idx).ffill(); o[f"don{n}/{m}"] = z
    for d in (.05, .08, .1, .15, .2): put(f"dd250<{d}", X / X.rolling(250, min_periods=200).max() - 1 > -d, X.rolling(250, min_periods=200).max())
    # B breadth
    for b in ("br20", "br50", "br100", "br200", "brl50", "brl200"):
        s = F[b]
        for e in (1, 5, 10, 20):
            q = s.ewm(span=e).mean() if e > 1 else s
            for th in (.3, .4, .5, .6): put(f"{b}e{e}>{th}", q > th, q)
        for hi, lo in ((.5, .3), (.5, .4), (.6, .4), (.6, .3), (.4, .25)): o[f"{b}h{hi}/{lo}"] = hyst(s, hi, lo)
        put(f"{b}up20", ma(s, 5) > ma(s, 5).shift(20), s.shift(25)); put(f"{b}5>60", ma(s, 5) > ma(s, 60), ma(s, 60))
    for b in ("nhnl20", "nhnl60", "nhnl250", "adv", "upval"):
        for e in (5, 10, 20, 50): q = F[b].ewm(span=e).mean(); put(f"{b}e{e}>0", q > 0, q)
    ad = F.adv.fillna(0).cumsum(); trend("AD", ad, ns=(50, 100), hs=(60,)); put("med60>0", F.med60 > 0, F.med60); put("med20>0", F.med20 > 0, F.med20); q = F.adv.ewm(span=10).mean()
    thr = (q > q.rolling(500, min_periods=250).quantile(.97)); put("thrust60", thr.rolling(60).max() > 0, q.rolling(500, min_periods=250).max())
    # C stress
    rv = r.rolling(20).std() * 243 ** .5; rv6 = r.rolling(60).std() * 243 ** .5
    for v, t in ((rv, "rv20"), (rv6, "rv60"), (F["corr"], "corr"), (F.disp.rolling(20).mean(), "disp"), (F.crash.rolling(20).mean(), "crash")):
        for p in (.5, .7, .85): put(f"{t}<q{p}", v < v.rolling(750, min_periods=400).quantile(p), v.rolling(750, min_periods=400).max())
    for th in (.12, .16, .2, .25): put(f"rv20<{th}", rv < th, rv)
    # D foreign flow (exchange files, 2020 on)
    fs = F.fnet / F.val
    for n in (5, 10, 20, 60, 120): put(f"flow{n}>0", F.fnet.rolling(n).sum() > 0, F.fnet.rolling(n).sum()); put(f"flow{n}up", fs.rolling(n).mean() > fs.rolling(250, min_periods=120).mean(), fs.rolling(250, min_periods=120).mean())
    put("fbr20>.5", F.fbreadth.rolling(20).mean() > F.fbreadth.rolling(250, min_periods=120).mean(), F.fbreadth.rolling(250, min_periods=120).mean())
    # E rupiah and Asian currencies (rise = weaker rupiah = bad)
    trend("IDR", Y.IDR, -1); fxv = Y.IDR.pct_change().rolling(20).std(); put("IDRvol<q.7", fxv < fxv.rolling(750, min_periods=400).quantile(.7), fxv.rolling(750, min_periods=400).max())
    for n, th in ((20, .02), (60, .03), (60, .05)): put(f"IDR{n}<+{th}", ch(Y.IDR, n) < th, Y.IDR.shift(n))
    asia = pd.DataFrame({k: Y[k].pct_change(fill_method=None).clip(-.03, .03) for k in ("KRW-X", "MYR-X", "THB-X", "SGD-X", "INR-X")}).mean(axis=1, skipna=True); av = Y["KRW-X"]; asia = (1 + asia.fillna(0)).cumprod().where(av.notna()); trend("ASIAFX", asia, -1, ns=(50, 100, 200), hs=(60,)); trend("DXY", Y["DX-Y.NYB"], -1, ns=(50, 100, 200), hs=(60,))
    # F Indonesian rates (up = bad)
    trend("ID10", Y.ID10, -1); trend("ID2", Y.ID2, -1); sp = Y.ID10 - Y["_TNX"]; trend("IDspr", sp, -1); ts = Y.ID10 - Y.ID2; put("IDts>0.5", ts > .5, ts); trend("IDts", ts, 1, ns=(100,), hs=(60,))
    for n, th in ((20, .3), (60, .5), (60, .25)): put(f"ID10ch{n}<{th}", Y.ID10 - Y.ID10.shift(n) < th, Y.ID10.shift(n))
    put("BI not up 120", Y.BI <= Y.BI.shift(120), Y.BI.shift(120)); put("BI down 250", Y.BI < Y.BI.shift(250), Y.BI.shift(250))
    # G commodities
    def bask(ks, need):
        d = pd.DataFrame({k: Y[k].pct_change(fill_method=None).clip(-.2, .2) for k in ks}); return (1 + d.mean(axis=1).fillna(0)).cumprod().where(d.notna().sum(axis=1).rolling(20).max() >= need)
    trend("COAL", bask(["ARLP", "BTU", "WHC.AX", "NHC.AX"], 2) if "WHC.AX" in Y else bask(["ARLP", "BTU", "NHC.AX"], 2)); trend("PALM", bask([k for k in ("2445.KL", "1961.KL", "5285.KL", "E5H.SI", "F34.SI", "CPO-F", "KPO-F") if k in Y], 2)); trend("NICK", Y["NICK.L"]); trend("COPR", Y["HG-F"]); trend("DBC", Y.DBC); trend("CUAU", Y["HG-F"] / Y.GLD)
    trend("CMDTY", bask([k for k in ("ARLP", "NHC.AX", "2445.KL", "F34.SI", "NICK.L", "HG-F") if k in Y], 3))
    # H emerging and world shares, credit, volatility
    for k in ("EEM", "EIDO", "EWM", "THD", "EPHE", "FXI", "SPY", "ACWI", "TLK"): trend(k, Y[k], ns=(50, 100, 200), hs=(60, 120))
    trend("EMx", bask(["EWM", "THD", "EPHE", "INDA", "EWZ", "EWY", "EWT", "EZA", "TUR"], 3)); trend("EIDO/EEM", Y.EIDO / Y.EEM); trend("EEM/SPY", Y.EEM / Y.SPY); trend("HYG/IEF", Y.HYG / Y.IEF); trend("EMB/IEF", Y.EMB / Y.IEF); trend("EMLC", Y.EMLC); trend("EMB", Y.EMB); trend("LQD/IEF", Y.LQD / Y.IEF)
    v = Y["_VIX"]; trend("VIX", v, -1, ns=(20, 50, 200), hs=(20, 60))
    for th in (18, 20, 22, 25, 30): put(f"VIX<{th}", v < th, v); put(f"VIXe20<{th}", v.ewm(span=20).mean() < th, v)
    mv = Y["_MOVE"]; put("MOVE<ma100", mv < ma(mv, 100), ma(mv, 100)); put("TNXch60<.4", Y["_TNX"] - Y["_TNX"].shift(60) < .4, Y["_TNX"].shift(60))
    # premium: EIDO in dollars against the IHSG in dollars, last 5 sessions (US holders buying ahead of Jakarta)
    xd = X / Y.IDR; pr = np.log(Y.EIDO / xd); pz = pr - pr.rolling(20).mean(); put("EIDOprem>0", pz > 0, pz); put("EIDOprem5up", pr.diff(5) > 0, pr.diff(5))
    # I calendar
    m = pd.Series(idx.month, idx); put("NovApr", m.isin([11, 12, 1, 2, 3, 4]), m * 1.); put("notMayAugSep", ~m.isin([5, 8, 9]), m * 1.)
    S = pd.DataFrame(o); fam = lambda k: ("price" if k[0] == "X" or k[:2] in ("EW",) and not k.startswith("EWM") or k[:2] == "LQ" and not k.startswith("LQD") or k[:3] in ("don", "dd2") else "breadth" if k[:2] in ("br", "nh", "ad", "AD", "up", "me", "th") else "stress" if k[:2] in ("rv", "co", "di", "cr") else
        "flow" if k[:2] in ("fl", "fb") else "rupiah" if k[:3] in ("IDR", "ASI", "DXY") else "rates" if k[:2] in ("ID", "BI") else "commodity" if k[:4] in ("COAL", "PALM", "NICK", "COPR", "CUAU", "CMDT") or k[:3] == "DBC" else "calendar" if k in ("NovApr", "notMayAugSep") else "world")
    return S, pd.Series({k: fam(k) for k in S})


if __name__ == "__main__":
    F, Y, cash, idx = load(); S, fam = states(F, Y, idx); r = F.X.pct_change().fillna(0); print(S.shape, sorted(set(["WHC.AX","MOVE"])-set(Y)), fam.value_counts().to_dict()); S.astype("float32").to_parquet(D / "states.parquet"); fam.to_csv(D / "fam.csv")
    hold = r["2008":]; T = {}
    for a, b, tag in (("2002", "2012", "early"), ("2013", "2026", "late"), ("2008", "2026", "all")):
        Z = acct(S, r, cash)[a:b]; ok = S[a:b].notna().mean() > .75; W = Z.loc[:, ok]; M = mets(W); M["ex"] = (W.sub(cash[a:b], axis=0)).mean() / W.std() * 243 ** .5; M["on"] = S[a:b].mean(); M["sw"] = S[a:b].diff().abs().sum() / (len(W) / 243); T[tag] = M
    A = T["all"].join(T["late"][["cagr", "ex", "dd"]].add_suffix("_l")).join(T["early"][["ex"]].add_suffix("_e")); A["fam"] = fam; print("index hold, early/late/all excess", [round(float(((r - cash)[a:b]).mean() / r[a:b].std() * 243 ** .5), 2) for a, b in (("2002", "2012"), ("2013", "2026"), ("2008", "2026"))])
    print(A.groupby("fam")[["cagr", "ex", "dd", "ex_l", "ex_e", "sw"]].median().round(2).to_string()); print(A.sort_values("ex", ascending=False).head(24).round(2).to_string()); A.to_csv(D / "states_table.csv")
    print("rank corr early vs late", A[["ex_e", "ex_l"]].corr("spearman").iloc[0, 1].round(2))
