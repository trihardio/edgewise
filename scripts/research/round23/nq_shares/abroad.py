"""Fresh proof of the night half: after late selling, long from the close to the next open. Hourly bars, so 'late' = the last 60 and 120 minutes (the 15 and 30 minute votes need finer bars).
First on the US funds, to see what the coarse form keeps of the real one, then on markets no round has read. Costs a side: the figure per market below."""
import sys, numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data" / "yh"
# one side in basis points: commission + half the spread, a round guess on the high side; taxes where a sale of a fund pays them (none of these funds pays stamp duty except as noted)
COST = {"E_TAIWAN": 10, "E_CSI300": 3, "E_NIFTY": 4, "E_BOVESPA": 4, "E_KOSPI": 4, "E_STI": 15, "E_MEXICO": 8, "E_HSTECH": 6, "E_HSCE": 5}

def table(k):
    h = pd.read_parquet(D / f"{k}_1h.parquet"); d = pd.read_parquet(D / f"{k}_1d.parquet")
    h = h[(h.High > 0)]; day = h.index.date
    g = h.groupby(day)
    n = g.size(); full = n >= n.median() - (0 if k[0] == "U" else 1)
    last, first = g.Close.last(), g.Open.first()
    c1 = g.Close.apply(lambda x: x.iloc[-2] if len(x) > 1 else np.nan); c2 = g.Close.apply(lambda x: x.iloc[-3] if len(x) > 2 else np.nan)
    d = d.copy(); d.index = [t.date() for t in d.index]; d = d[~d.index.duplicated()]
    o, c, div = d.Open, d.Close, d.get("Dividends", pd.Series(0, d.index)).fillna(0)
    t = pd.DataFrame(dict(v1=(last < c1) * 1., v2=(last < c2) * 1., full=full, c=c.reindex(last.index), hl=last, o=o.reindex(last.index), ho=first, div=div.reindex(last.index)))
    t["night"] = (t.o.shift(-1) + t["div"].shift(-1)) / t.c - 1
    return t.dropna()

def line(k):
    t = table(k); v = (t.v1 + t.v2) / 2 * t.full; c = COST.get(k, 3) / 1e4; r = t.night
    bad = (r.abs() > .12).sum(); r = r.clip(-.12, .12); x = v * r - 2 * c * v; s = lambda q: q.mean() / q.std() * 252 ** .5
    lo, hi = r[v == 0], r[v == 1]; rg = np.random.default_rng(0); d = hi.mean() - lo.mean(); se = (hi.var() / len(hi) + lo.var() / len(lo)) ** .5
    return dict(k=k, days=len(t), sold=round(v.mean(), 2), all_bp=r.mean() * 1e4, down_bp=hi.mean() * 1e4, up_bp=lo.mean() * 1e4, diff_t=d / se, gross_sr=s(v * r), net_sr=s(x), always=s(r - 2 * c), stale_open=(t.o.shift(-1) == t.c).mean(), y24=s(x[[i.year == 2024 for i in x.index]]), y25=s(x[[i.year == 2025 for i in x.index]]), y26=s(x[[i.year == 2026 for i in x.index]]), bad=bad), pd.Series(x.values, pd.to_datetime(x.index), name=k), pd.Series((v * r).values, pd.to_datetime(x.index), name=k)

if __name__ == "__main__":
    ks = sorted(p.name[:-11] for p in D.glob("[EU]_*_1h.parquet")); L = [line(k) for k in ks]
    T = pd.DataFrame([l[0] for l in L]).set_index("k"); print(T.round(2).to_string())
    A = pd.concat([l[1] for l in L if l[0]["k"][0] == "E"], axis=1); G = pd.concat([l[2] for l in L if l[0]["k"][0] == "E"], axis=1)
    m, q = A.mean(axis=1).fillna(0), G.mean(axis=1).fillna(0); print("equal mix abroad, net / gross Sharpe", round(m.mean() / m.std() * 252 ** .5, 2), round(q.mean() / q.std() * 252 ** .5, 2), "markets with a positive gap", (T.loc[T.index.str[0] == "E", "diff_t"] > 0).sum(), "of", (T.index.str[0] == "E").sum())
    A.to_parquet(D.parent / "abroad.parquet")
