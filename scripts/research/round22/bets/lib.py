"""Shared pieces: features of round 21's rule, quotes of a series as one row a market and minute, betting and printing."""
import glob, pathlib, sys, numpy as np, pandas as pd
D = pathlib.Path(__file__).resolve().parent; R21 = D.parents[1] / "round21/wildcard"; ROOT = D.parents[3]; sys.path.append(str(R21))
import logit
fee = lambda x: .07 * x * (1 - x)
lg = lambda x: np.log(np.clip(x, .003, .997) / (1 - np.clip(x, .003, .997)))
FEAT = ["z0"] + [f"r{a}" for a in (1, 3, 5, 15, 30, 60, 240)] + [f"i{a}" for a in (1, 5, 15, 60)]

def grid(p):
    """Bars indexed by open time -> full minute grid indexed by CLOSE time (what is known at that moment)."""
    p = p[~p.index.duplicated()].sort_index().asfreq("min"); p.index = p.index + pd.Timedelta(minutes=1); return p

def feats(p, o, ks):
    """p: grid() with open high low close qv tb; o: market open times (indexed by ticker). Long frame t, k, FEAT."""
    C = p.close; r = np.log(C).diff(); s = np.sqrt((r ** 2).rolling(60, min_periods=30).mean() * .5 + (r ** 2).rolling(1440, min_periods=600).mean() * .5)
    ref = (p.open + p.high + p.low + p.close) / 4; I = {a: (2 * p.tb - p.qv).rolling(a).sum() / p.qv.rolling(a).sum() for a in (1, 5, 15, 60)}; at = lambda x, t: x.reindex(t).to_numpy(float); F = []
    for k in ks:
        t = o + pd.Timedelta(minutes=k); S = at(s, t); f = pd.DataFrame({"t": o.index, "k": k}); f["z0"] = np.log(at(C, t) / at(ref, o)) / (S * (15 - k - .6) ** .5)
        for a in (1, 3, 5, 15, 30, 60, 240): f[f"r{a}"] = np.clip(np.log(at(C, t) / at(C, t - pd.Timedelta(minutes=a))) / (S * a ** .5), -4, 4)
        for a in I: f[f"i{a}"] = at(I[a], t)
        f["S"] = S; F.append(f)
    return pd.concat(F, ignore_index=True).replace([np.inf, -np.inf], np.nan).dropna()

def lists(series):
    l = pd.read_parquet(D / f"data/list_{series}.parquet").drop_duplicates("t"); l = l[l.result.isin(["yes", "no"])]
    l["yes"] = (l.result == "yes") * 1.; l["o"] = pd.to_datetime(l.open, unit="s").astype("datetime64[ns]"); l["c"] = pd.to_datetime(l.close, unit="s").astype("datetime64[ns]"); return l.set_index("t").sort_values("c")

def quotes(name, l, a="2026-10-27", z="2027"):
    """Quotes at the end of minute k after the open; bid1/ask1 = one minute later."""
    q = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(D / f"data/q/{name}_*.parquet"))) if a <= f[-18:-8] < z]); q = q[q.t.isin(l.index)].drop_duplicates(["t", "ts"])
    q["k"] = ((q.ts - q.t.map(l.open)) / 60).round().astype(int); q = q[(q.k >= 0) & (q.k <= 15)].sort_values(["t", "k"]).drop(columns="ts").reset_index(drop=True)
    g = q.groupby("t"); same = g.k.shift(-1) == q.k + 1
    for c in ("bid", "ask"): q[c + "1"] = g[c].shift(-1).where(same)
    return q

def bets(z, ed, slip=0., late=False, p="X"):
    """First minute that qualifies, one bet a market. late: same choice, filled at the next minute's quote."""
    y = z.ask + slip; n = 1 - z.bid + slip; a = z[z[p] - y - fee(y) > ed].assign(side=1); b = z[(1 - z[p]) - n - fee(n) > ed].assign(side=-1)
    b = pd.concat([a, b]).sort_values(["c", "t", "k"]).drop_duplicates("t"); u, v = ("bid1", "ask1") if late else ("bid", "ask")
    x = np.where(b.side > 0, b[v], 1 - b[u]) + slip; b["cost"] = x + fee(x); b["pl"] = np.where(b.side > 0, b.yes, 1 - b.yes) - b.cost; return b[(x < .9999) & (x > 0)].dropna(subset=["pl"])

def line(n, b, by=None):
    if len(b) < 5: print(n, "bets", len(b)); return
    g = b.pl.groupby(b.c.dt.date).sum(); t = g.mean() / g.std() * len(g) ** .5
    x = b.groupby(by).pl.agg(["mean", "size"]) if by else None; tail = " | " + " ".join(f"{k}:{100 * r['mean']:+.1f}({int(r['size'])})" for k, r in x.iterrows()) if by else ""
    print(f"{n:44s} bets {len(b):5d} days {len(g):3d} win {100 * (b.pl > 0).mean():.1f} cost {b.cost.mean():.2f} {100 * b.pl.mean():+.2f}c a bet, day t {t:+.1f}{tail}", flush=True)

loss = lambda u, v: -(v * np.log(u.clip(.002, .998)) + (1 - v) * np.log(1 - u.clip(.002, .998)))
