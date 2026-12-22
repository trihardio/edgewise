"""Facts known at each day's 24:00 UTC, as centred percentile ranks inside the top 100, one row per coin-day (data/long.parquet)."""
import sys
from lib import *
sys.path.insert(0, str(R18)); sys.dont_write_bytecode = True


def facts(P):
    R = {k: P.fact(k) for k in ("sf", "qv", "sf_dn", "qv_dn", "sf_up", "qv_up", "nbuy", "r2", "r3", "absr", "rsf", "sf2", "sf_us", "qv_us", "sf_asia", "qv_asia",
                                "s_asia", "s_us", "prem", "oiv_last", "oi_last", "ls_mean", "tta_mean", "ttp_mean", "r2dn")}
    s = lambda k, n: R[k].rolling(n, min_periods=int(n * .8)).sum()  # noqa: E731
    m = lambda x, n: x.rolling(n, min_periods=max(1, int(n * .7))).mean()  # noqa: E731
    r = P.c.pct_change(fill_method=None)
    btc = r["binance:BTCUSDT"]
    beta = r.rolling(60, min_periods=30).cov(btc).div(btc.rolling(60, min_periods=30).var(), axis=0)
    resid = r - beta.shift(1).mul(btc, axis=0)
    F = {f"tk{n}": m(P.taker, n) for n in (1, 3, 7, 14, 28)}
    F |= {f"nf{n}": s("sf", n) / s("qv", n) for n in (3, 7, 14, 28)}          # quote-weighted net flow
    F["tk7_own"] = m(P.taker, 7) - m(P.taker, 90)                             # flow against the coin's own habit
    F["tk28_own"] = m(P.taker, 28) - m(P.taker, 120)
    F["nbuy7"], F["nbuy28"] = s("nbuy", 7), s("nbuy", 28)
    F["chase7"], F["absorb7"] = s("sf_up", 7) / s("qv_up", 7), s("sf_dn", 7) / s("qv_dn", 7)
    F["flow_us7"], F["flow_asia7"] = s("sf_us", 7) / s("qv_us", 7), s("sf_asia", 7) / s("qv_asia", 7)
    F["flowcorr14"] = s("rsf", 14) / np.sqrt(s("r2", 14) * s("sf2", 14))
    F |= {f"fu{n}": m(P.fund, n) for n in (1, 3, 7, 14, 30)}
    F["fu_chg"] = F["fu3"] - F["fu30"]
    F |= {f"pr{n}": m(R["prem"], n) for n in (1, 7, 28)}
    F |= {f"ret{n}": P.c / P.c.shift(n) - 1 for n in (1, 3, 7, 14, 30, 90)}
    F["res7"], F["res30"] = resid.rolling(7, min_periods=7).sum(), resid.rolling(30, min_periods=25).sum()
    F["resmom30_8"] = resid.shift(7).rolling(23, min_periods=18).sum()
    F["high90"], F["low90"] = P.c / P.h.rolling(90, min_periods=30).max(), P.c / P.l.rolling(90, min_periods=30).min()
    F["clv5"] = ((P.c - P.l) / (P.h - P.l)).where(P.h > P.l).rolling(5, min_periods=4).mean()
    F["vol30"], F["vol7"] = P.vol, np.sqrt(s("r2", 7))
    F["volchg"] = F["vol7"] / F["vol30"]
    F["ivol30"], F["beta60"], F["max30"] = resid.rolling(30, min_periods=20).std(), beta, r.rolling(30, min_periods=20).max()
    F["skew14"], F["downvar14"] = s("r3", 14) / s("r2", 14) ** 1.5, s("r2dn", 14) / s("r2", 14)
    F["volshock"], F["qvtrend"] = np.log(m(P.qv, 3) / P.med), np.log(P.med / P.med.shift(60))
    F["size"], F["age"], F["impact14"] = P.med, P.age, s("absr", 14) / s("qv", 14)
    F["us_asia30"] = s("s_us", 30) - s("s_asia", 30)
    oi = R["oiv_last"]
    F["oi7"], F["oi30"], F["oi_qv"] = R["oi_last"] / R["oi_last"].shift(7), R["oi_last"] / R["oi_last"].shift(30), oi / P.med
    F["flow_oi7"], F["flow_oi28"] = s("sf", 7) / m(oi, 7), s("sf", 28) / m(oi, 28)
    F["ls7"], F["ls_chg"] = m(R["ls_mean"], 7), R["ls_mean"] / m(R["ls_mean"], 30)
    F["tta7"], F["ttp7"] = m(R["tta_mean"], 7), m(R["ttp_mean"], 7)
    F["smart7"] = np.log(F["ttp7"] / F["ls7"])                                # large accounts' positions against the crowd's
    import facts as X
    S = X.spot("full", P.idx, pd.Index(P.cols))
    st = (S["tbq"] / S["qv"]).where(S["qv"] > 0).astype(float)
    F["sp7"], F["sp28"] = m(st, 7), m(st, 28)
    F["sp_minus_pp7"] = F["sp7"] - F["tk7"]
    F["sp_share14"] = np.log(m(S["qv"], 14).where(lambda v: v > 0) / m(P.qv, 14))
    F["basis7"] = m(P.c / S["close"], 7)
    F["basis7"] = F["basis7"].where((F["basis7"] - 1).abs() < .2)              # 1000X contracts do not match spot units
    return F


def main():
    P = Panel()
    u = P.uni(100)
    u &= P.taker.rolling(7, min_periods=5).mean().notna()
    ii, jj = np.where(u.to_numpy())
    D = {"d": ii.astype(np.int16), "s": jj.astype(np.int16)}
    for k, x in facts(P).items():
        D[k] = pct(x.replace([np.inf, -np.inf], np.nan), u).to_numpy()[ii, jj].astype(np.float32)
    D["rank"] = P.rank.to_numpy()[ii, jj].astype(np.float32)
    D["vol"] = P.vol.to_numpy()[ii, jj].astype(np.float32)
    n = P.net
    for h in (1, 3, 7, 14, 28):                                                # held from the next open for h days, funding included
        y = sum(n.shift(-i) for i in range(1, h + 1))
        D[f"y{h}"] = y.to_numpy()[ii, jj].astype(np.float32)
    L = pd.DataFrame(D)
    L.to_parquet(HERE / "data/long.parquet")
    print(L.shape, (L.isna().groupby(P.idx.year[L.d.to_numpy()]).mean() * 100).loc[:, lambda t: t.max() > 20].round(0).T.to_string())


if __name__ == "__main__":
    main()
