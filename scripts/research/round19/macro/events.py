"""Auction cycle and month-end rebalancing on bond and index futures. World lab read these on 2003-2017; 2018-26 is unseen for them."""
import json, subprocess, numpy as np, pandas as pd, lib as L, warnings; warnings.filterwarnings("ignore")
f = L.D / "auctions.json"
if not f.exists():
    u = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query?fields=auction_date,announcemt_date,security_type,security_term,original_security_term,inflation_index_security,floating_rate&filter=auction_date:gte:1980-01-01,security_type:in:(Note,Bond)&page%5Bsize%5D=10000"
    f.write_bytes(subprocess.run(["curl", "-sSfL", "-g", "-m", "90", u], capture_output=True, check=True).stdout)
j = pd.DataFrame(json.load(open(f))["data"]); j = j[(j.inflation_index_security != "Yes")]; j["auction_date"] = pd.to_datetime(j.auction_date)
print(len(j), j.auction_date.min().date(), j.auction_date.max().date(), j.groupby("original_security_term").size().to_dict())
m, p = L.load(ext=False); r = (p["chg"] / p["px"].shift().abs())[["US20", "US10", "US5", "US2", "SP500"]]
# TLT/IEF/SPY excess returns carry the test past 2024-03
d = pd.read_parquet(L.D / "etf.parquet"); A = pd.DataFrame({k: d[f"Adj Close|{k}"] for k in ("TLT", "IEF", "SPY")}).dropna(how="all")
rt = pd.read_parquet(L.D / "x_rates.parquet").DTB3; rf = rt.reindex(A.index.union(rt.index)).ffill().shift(1).reindex(A.index) / 25200
E = A.pct_change(fill_method=None).sub(rf, axis=0)
P = [("80s", "1980", "1989"), ("90s", "1990", "1999"), ("00-09", "2000", "2009"), ("10-17", "2010", "2017"), ("18-26", "2018", "2026")]
rows = []; keep = {}; dbl = {}
def test(name, x, w, side, lag=1):
    """w: position decided at close t (dates known ahead), earning t+lag. side: cost of one side as a fraction."""
    x = x.dropna(); h = w.reindex(x.index).fillna(0).shift(lag).fillna(0); y = h * x - h.diff().abs().fillna(0) * side; y = y[x.index[0]:]
    keep[name] = y; dbl[name] = y - h.diff().abs().fillna(0) * side; rows.append(L.trial("event", name, y)); n = (h.diff().abs() > 0).sum()
    print(f"{name:34s}", " ".join(f"{L.sr(y[a:b]):5.2f}" if len(y[a:b]) > 300 else "    -" for _, a, b in P), f"| 18-26 {1e4*y['2018':].mean()*252/100:5.1f}%/yr bp/held day {1e4*y['2018':][h['2018':]!=0].mean():5.1f} | all {L.sr(y):5.2f}")
    return y
def windows(idx, dates, a, b):
    """1 on closes a..b-1 days relative to the auction day, so it earns days a+1..b."""
    w = np.zeros(len(idx)); i = idx.get_indexer(dates); i = i[i >= 0]
    for k in i: w[max(k + a, 0):max(k + b, 0)] = 1
    return pd.Series(w, idx)
T30 = pd.DatetimeIndex(sorted(set(j[j.original_security_term.str.startswith(("30-Year", "29-Year"))].auction_date)))
T10 = pd.DatetimeIndex(sorted(set(j[j.original_security_term.str.startswith(("10-Year", "9-Year"))].auction_date)))
for nm, x, dt, s in (("30y on ZB", r.US20, T30, 1.5e-4), ("30y on TLT", E.TLT, T30, 5e-4), ("10y on ZN", r.US10, T10, 1.5e-4), ("10y on IEF", E.IEF, T10, 5e-4)):
    i = x.dropna().index
    b, a = windows(i, dt, -5, 0), windows(i, dt, 0, 5)
    test(nm + " short before", x, -b, s); test(nm + " long after", x, a, s); test(nm + " both", x, a - b, s)
def month_end(i, n): 
    q = pd.Series(1, i).groupby(i.to_period("M")).cumcount(ascending=False); return q
for sname, s, bnd, si in (("ES/ZB", r.SP500, r.US20, 1.5e-4), ("SPY/TLT", E.SPY, E.TLT, 5e-4)):
    X = pd.concat([s, bnd], axis=1).dropna(); X.columns = ["s", "b"]; i = X.index; per = i.to_period("M")
    cs, cb = (1 + X.s).groupby(per).cumprod(), (1 + X.b).groupby(per).cumprod(); drift = .6 * cs / (.6 * cs + .4 * cb) - .6
    left = pd.Series(1, i).groupby(per).cumcount(ascending=False)       # trading days left in the month; exchange calendar known ahead
    on = (left <= 5) & (left >= 1); sig = -np.sign(drift).where(on, 0); lin = (-(drift / .01).clip(-2, 2)).where(on, 0)
    for l in (1, 2): test(f"rebal last5 {sname} stock lag{l}", X.s, sig, si, l)
    test(f"rebal last5 {sname} stock-bond", X.s - X.b, sig, 2 * si); test(f"rebal last5 {sname} linear", X.s - X.b, lin, 2 * si)
    first = pd.Series(1, i).groupby(per).cumcount(); dr = drift.groupby(per).last().shift(1); ds = pd.Series(per, i).map(dr)
    test(f"reversal first5 {sname}", X.s, np.sign(ds).where(first < 5, 0), si)
L.log(rows); pd.DataFrame(keep).to_parquet(L.D / "Yevents.parquet"); pd.DataFrame(dbl).to_parquet(L.D / "Yevents_2x.parquet")
