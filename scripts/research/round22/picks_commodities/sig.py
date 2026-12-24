"""Every signal as a table of raw values, high = should rise. Known at the close of the day it stands on."""
from lib import *
CODE = dict(CORN="002602", SOYBEAN="005602", WHEAT="001602", REDWHEAT="001612", SOYMEAL="026603", SOYOIL="007601", OATIES="004603", RICE="039601", COCOA="073732", COFFEE="083731", COTTON2="033661", SUGAR11="080732", OJ="040701", LIVECOW="057642", LEANHOG="054642",
            FEEDCOW="061641", GOLD="088691", SILVER="084691", COPPER="085692", PLAT="076651", PALLAD="075651", CRUDE_W="067651", HEATOIL="022651", GAS_US="023651", GASOILINE="111659")
def released(d):
    """Day a positions report could be read: Friday after the Tuesday; the shutdowns of 2013, 2018-19 and 2025 and the 2023 outage came out late (cautious dates)."""
    d = pd.DatetimeIndex(d).astype("datetime64[ns]"); o = pd.Series(d + pd.Timedelta(days=3), range(len(d)))
    for a, b, c in (("2013-10-01", "2013-10-22", "2013-11-01"), ("2018-12-24", "2019-02-26", "2019-03-08"), ("2023-01-31", "2023-03-07", "2023-03-17"), ("2025-09-30", "2025-12-16", None), ("2025-12-17", "2026-01-13", "2026-01-23")):
        q = np.asarray((d >= a) & (d <= b)); o[q] = pd.Timestamp(c) if c else (pd.Series(d, range(len(d))) + pd.Timedelta(days=50))[q]
    return pd.DatetimeIndex(o)
def onto(s, ix, limit=12):
    s = s[~s.index.duplicated(keep="last")].sort_index(); return s.reindex(ix.union(s.index)).ffill(limit=limit).reindex(ix)
def cot(ix):
    o = {}; ix = ix.astype("datetime64[ns]")
    for n in CODE:
        d = pd.read_csv(D / f"cot/{n}.csv", parse_dates=[0]).set_index("report_date_as_yyyy_mm_dd").astype(float); d = d[d.open_interest_all > 0]; oi = d.open_interest_all; q = released(d.index)
        for k, a, b in (("mm", "m_money_positions_long_all", "m_money_positions_short_all"), ("prod", "prod_merc_positions_long", "prod_merc_positions_short"), ("swap", "swap_positions_long_all", "swap__positions_short_all"),
                        ("small", "nonrept_positions_long_all", "nonrept_positions_short_all"), ("other", "other_rept_positions_long", "other_rept_positions_short")):
            net = (d[a] - d[b]) / oi
            for nm, v in ((k, net), (k + "_52", net.rolling(52, min_periods=40).mean()), (k + "_d1", net.diff()), (k + "_d4", net.diff(4)), (k + "_d13", net.diff(13)), (k + "_z", (net - net.rolling(156, min_periods=100).mean()) / net.rolling(156, min_periods=100).std())):
                o.setdefault(nm, {})[n] = onto(v.set_axis(q), ix)
        for w in (13, 26, 52): o.setdefault(f"oi_{w}", {})[n] = onto(np.log(oi / oi.shift(w)).set_axis(q), ix)
    return {k: pd.DataFrame(v).reindex(columns=C) for k, v in o.items()}
def price_signals(px, r, k, s):
    """Facts that any futures market has: curve, trend, front against next, skew, calm, reversal, value, season."""
    v = vol(r); F = {}; cs = r.fillna(0).cumsum().where(px.notna()); k5 = k.rolling(5, min_periods=1).mean(); k21 = k.rolling(21, min_periods=5).mean(); ky = k.rolling(252, min_periods=150).mean()
    F["carry|level"] = k5; F["carry|a month"] = k21; F["carry|3 months"] = k.rolling(63, min_periods=20).mean(); F["carry|a year"] = ky; F["carry|over risk"] = k5 / v
    F["carry|less own year"] = k5 - ky; F["carry|month less own year"] = k21 - ky; F["carry|change 3 months"] = k5 - k5.shift(63)
    F["carry|less same season"] = k5 - sum(k21.shift(252 * j - 10) for j in (1, 2, 3)) / 3
    for d in (21, 63, 126, 189, 252): F[f"trend|{d}"] = cs - cs.shift(d); F[f"trend|{d} over risk"] = (cs - cs.shift(d)) / v
    F["trend|252 less last 21"] = cs.shift(21) - cs.shift(252); F["trend|near its year high"] = -(cs.rolling(252, min_periods=200).max() - cs) / v
    F["trend|blend"] = sum(rank(cs - cs.shift(d)) for d in (21, 63, 126, 252)) / 4
    sc = s.fillna(0).cumsum()
    for d in (63, 126, 252): F[f"front against next|{d}"] = (sc - sc.shift(d)).where(s.notna().rolling(d).mean() > .8)
    for d in (63, 252): F[f"skew|{d}"] = -r.rolling(d, min_periods=d * 3 // 4).skew()
    F["calm|vol"] = -v; F["calm|vol change"] = -(r.rolling(21).std() / r.rolling(252, min_periods=200).std())
    F["reversal|5"] = -(cs - cs.shift(5)); F["reversal|10"] = -(cs - cs.shift(10)); F["value|3 years"] = -(cs.shift(252) - cs.shift(756)); F["value|5 years"] = -(cs.shift(252) - cs.shift(1260))
    mr = r.fillna(0).groupby([r.index.year, r.index.month]).sum().where(r.notna().groupby([r.index.year, r.index.month]).sum() > 10); nx = r.index + pd.Timedelta(days=12)      # month the position will mostly be held in
    mr.index.names = ["y", "mo"]
    for yrs in (5, 10):
        a = pd.concat({q: mr.xs(q, level="mo").reindex(range(mr.index[0][0], nx[-1].year + 1)).shift(1).rolling(yrs, min_periods=min(yrs - 1, 6)).mean() for q in range(1, 13)}, names=["mo", "y"]).swaplevel()
        F[f"season|{yrs} years"] = a.reindex(pd.MultiIndex.from_arrays([nx.year, nx.month])).set_axis(r.index)
    return {a: b.where(px.notna()).replace([np.inf, -np.inf], np.nan) for a, b in F.items()}
def signals(px, r, k, s):
    F = price_signals(px, r, k, s); z = cot(px.index)
    for a, g in {"mm": 1, "prod": -1, "swap": 1, "small": 1, "other": 1}.items():
        for b in ("", "_52", "_d1", "_d4", "_d13", "_z"): F[f"positions|{a}{b}"] = (z[a + b] * g).set_axis(px.index).where(px.notna())
    for w in (13, 26, 52): F[f"positions|open interest {w}"] = z[f"oi_{w}"].set_axis(px.index).where(px.notna())
    return F
if __name__ == "__main__":
    m, px, r, k, s = panel(); F = signals(px, r, k, s); pd.to_pickle({a: b["1985":].astype("float32") for a, b in F.items()}, D / "sig.pkl"); cost = costs(m, px.index, C)
    for how in ("all", "group"):
        print("== ranked over", how)
        for n, f in F.items():
            W = size(rank(f, by=SEC if how == "group" else None), r)["1986":]; y, y2 = (run(W, r, cost, q) for q in (1, 2)); line(n, y, y2, W); y = live(y); log(how, n, y, y2[y.index[0]:])
