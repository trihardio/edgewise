"""Cboe indexes hedged with the delta of the option they really hold (strike known from the roll rule), not a slow regression beta. Then the two keys, as a daily tilt."""
from panel import *
P = pd.read_parquet(H / "data/panel.parquet"); ex = (P.spx - P.rf).fillna(0); d = P.index; lvl = (1 + P.spx.fillna(0)).cumprod(); vix = P.VIX.ffill().fillna(20) / 100
fr = {"M": pd.date_range("1986-01-01", "2027-03-01", freq="WOM-3FRI"), "W": pd.date_range("1986-01-01", "2027-03-01", freq="W-FRI")}
def deltas(freq, target, lag=0):
    """share of the S&P held by one unit of a covered call (target: call delta at the roll, .5 = at the money); a put-write at .5 is the same thing."""
    f = fr[freq]; roll = [d[d.searchsorted(x, "right") - 1] for x in f if x <= d[-1]]; nxt = pd.Series(f[np.minimum(f.searchsorted(d, "right"), len(f) - 1)], d); T = ((nxt - d).dt.days.clip(lower=0) + .3) / 365; s = vix * np.sqrt(T)
    K0 = lvl * np.exp(-norm.ppf(target) * s + s ** 2 / 2) if target != .5 else lvl; K = K0.reindex(roll).reindex(d, method="ffill"); return pd.Series(1 - norm.cdf((np.log(lvl / K) + s ** 2 / 2) / s), d)
D = {"PUT": deltas("M", .5), "BXM": deltas("M", .5), "BXMD": deltas("M", .3), "WPUT": deltas("W", .5)}
def hedged(s, hc=.0001):
    q = D[s].shift(1); return P[s] - P.rf - q * ex - q.diff().abs() * hc
def sr(x): x = x.dropna(); return x.mean() / x.std() * 252 ** .5 if len(x) > 40 else np.nan
if __name__ == "__main__":
    X = pd.DataFrame({s: hedged(s) for s in D}); er = (("1991", "2005"), ("2006", "2018"), ("2019", "2026")); f = lambda x: [round(float(sr(x.loc[a:b])), 2) for a, b in er]
    print("fit R2 with index", {s: round(float((P[s] - P.rf).corr(D[s].shift() * ex) ** 2), 3) for s in D}); print("always", {s: f(X[s]) for s in X}); print("%/yr", {s: [round(float(X[s].loc[a:b].mean() * 25200), 2) for a, b in er] for s in X}); print("vol", (X["2006":].std() * 1587).round(1).to_dict(), "worst days", {s: X[s].dropna().nsmallest(3).mul(100).round(1).to_dict() for s in ("PUT", "BXMD")})
    kv, term = pct(P.VIX), (P.VIX / P.VIX3M).fillna(P.VIX / P.VIX.rolling(63).mean()); vr = P.VIX - P.rv21; rows = []
    G = {"VIX rank": kv, "RC21": pct(P.RC21), "RC63": pct(P.RC63), "COR1M": pct(P.COR1M), "COR3M": pct(P.COR3M), "term": term, "VIX-rv21": vr, "VIX-rv21 rank": pct(vr), "COR1M-RC21": pct(P.COR1M - P.RC21), "VVIX": pct(P.VVIX), "SKEW": pct(P.SKEW), "DSPX": pct(P.DSPX), "VIX level": P.VIX}
    for n, g in G.items():
        for s in ("PUT", "BXMD", "BXM"):
            r = []
            for a, b in er[1:]: z = pd.concat([g.shift(2), X[s]], axis=1).loc[a:b].dropna(); z.columns = ["g", "x"]; r.append(z.groupby(pd.qcut(z.g, 4, labels=False, duplicates="drop")).x.agg(sr).round(2).tolist() if len(z) > 300 else None)
            rows.append((n, s, r))
    for r in rows: print(*r)
    kc = pct(P.RC21)
    for s in ("PUT", "BXMD", "BXM", "WPUT"):
        print(s, {a + b: f(X[s].where((kv.shift(2) > .5) == (a == "V+")).where((kc.shift(2) > .5) == (b == "C+"))) for a in ("V+", "V-") for b in ("C+", "C-")})
