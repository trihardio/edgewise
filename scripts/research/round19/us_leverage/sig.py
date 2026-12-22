"""Signal library: each is a 0..1 series for an index, known at the close of its date."""
import itertools
from lib import *
Yc, Yh, Yl = Y["Close"], Y["High"], Y["Low"]; F = pd.read_parquet(HERE / "data/fred.parquet")
idx = P.index
def daily(s, lag=1): return s.dropna().reindex(idx.union(s.index)).ffill().reindex(idx).shift(lag)
# UNRATE for month m is published in early m+1: usable from the 10th of the next month
_u = F["UNRATE"].dropna(); _u.index = _u.index + pd.offsets.MonthBegin(1) + pd.Timedelta(days=9)
UN = daily((_u > _u.rolling(12).mean()).astype(float), 0)
_i = F["ICSA"].dropna().rolling(4).mean(); _i.index = _i.index + pd.Timedelta(days=6)
CL = daily((_i > _i.rolling(26).mean() * 1.05).astype(float), 0)
BA = daily(F["BAA10Y"], 1)
D10 = daily(F["DGS10"], 1)
def month_pos():
    m = pd.Series(idx.to_period("M"), idx); n = m.groupby(m.values).cumcount() + 1; k = m.groupby(m.values).transform("size") - n
    return n, k   # n-th trading day from 1, k trading days left (calendar, known ahead)
N, K = month_pos()
def signals(u):
    px = I[u].where(P[u].notna()); r = P[u]; S = {}
    for n in (50, 100, 150, 200, 250): S[f"sma{n}"] = hyst(px, n, .02 if n >= 100 else .01)
    for n in (21, 63, 126, 252): S[f"mom{n}"] = (px > px.shift(n) * (I["cash0"] / I["cash0"].shift(n))).astype(float)
    S["mom12_1"] = (px.shift(21) > px.shift(252)).astype(float)
    S["gold_x"] = (px.rolling(50).mean() > px.rolling(200).mean()).astype(float)
    S["dd<10"] = (px > px.rolling(252).max() * .90).astype(float)
    S["un_or_sma"] = ((S["sma200"] == 1) | (UN == 0)).astype(float)
    S["cl_or_sma"] = ((S["sma200"] == 1) | (CL == 0)).astype(float)
    v = r.rolling(20).std(); S["vol<med"] = (v < v.rolling(1260, min_periods=500).median()).astype(float)
    S["vol<80p"] = (v < v.rolling(1260, min_periods=500).quantile(.8)).astype(float)
    S["volfall"] = (v < r.rolling(60).std()).astype(float)
    S["baa_ok"] = (BA < BA.rolling(120).mean()).astype(float).where(BA.notna())
    S["rate_dn"] = (D10 < D10.rolling(200).mean()).astype(float).where(D10.notna())
    S["bond_up"] = hyst(I["LTB"], 150, .01)
    S["tom"] = ((K <= 1) | (N <= 3)).astype(float).where(px.notna()).shift(-2)   # the position earned: last day + first 3; dates known ahead
    S["not_tom"] = 1 - S["tom"]
    S["winter"] = pd.Series(np.isin(idx.month, [11, 12, 1, 2, 3, 4]), idx).astype(float)
    S["rsi2<20"] = (rsi(px, 2) < 20).astype(float); S["rsi2>80"] = (rsi(px, 2) > 80).astype(float)
    S["dn5"] = (px.pct_change(5) < -.02).astype(float)
    x, z = P["VIX"], P["VIX3M"]
    S["vix<20"] = (x < 20).astype(float).where(x.notna()); S["ctg"] = (x < z).astype(float).where(z.notna()); S["ctg5"] = (x < z * .92).astype(float).where(z.notna())
    S["vixdn"] = (x < x.rolling(10).mean()).astype(float).where(x.notna())
    iv = x - v * 1587; S["vrp>0"] = (iv > 0).astype(float).where(x.notna()); S["vrp>4"] = (iv > 4).astype(float).where(x.notna())
    return pd.DataFrame(S)
def rsi(p, n):
    d = p.diff(); a = d.clip(lower=0).ewm(alpha=1 / n).mean(); b = (-d).clip(lower=0).ewm(alpha=1 / n).mean(); return 100 * a / (a + b)
I["cash0"] = (1 + P["cash"].fillna(0)).cumprod()
if __name__ == "__main__":
    eras = [("1973", "1999"), ("2000", "2012"), ("2013", "2026")]
    print("excess %/yr of the underlying ON minus OFF days (lag 2), t of the difference | share on")
    for u in ("NDX", "SPX"):
        S = signals(u); x = P[u] - P["cash"]
        for k in S:
            o = []
            for lag in (2, 1):
                h = S[k].shift(lag)
                for a, b in eras:
                    d = pd.concat([x, h], axis=1).loc[a:b].dropna(); d.columns = ["x", "h"]; on, off = d.x[d.h > .5], d.x[d.h <= .5]
                    if len(on) < 60 or len(off) < 60: o.append("   -      "); continue
                    t = (on.mean() - off.mean()) / (on.var() / len(on) + off.var() / len(off)) ** .5
                    o.append(f"{on.mean()*25200:4.0f}/{off.mean()*25200:4.0f}" + (f"({t:4.1f})" if lag == 2 else ""))
            print(u, k.ljust(9), " ".join(o), f"{S[k].mean():.2f}")
