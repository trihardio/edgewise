"""Round-the-clock stock perps on Binance: daily panel at any hour, books, costs."""
import json, glob, numpy as np, pandas as pd, pathlib
D = pathlib.Path(__file__).parent / "data/tradfi"
META = {x["symbol"]: x for x in json.load(open(D / "meta.json"))}
EQ = {"EQUITY", "KR_EQUITY", "HK_EQUITY", "CN_EQUITY", "TW_EQUITY"}
def hourly(kinds=EQ, start="2026-01-28"):
    r = {f.split("/")[-1][:-8]: pd.read_parquet(f) for f in sorted(glob.glob(str(D / "*.parquet")))}
    r = {k: v for k, v in r.items() if META[k]["underlyingType"] in kinds}
    for k, d in r.items():                             # share splits show as raw price jumps in the feed: put earlier prices on today's share count
        j = (d["o"] / d["c"].shift(1)); hit = j[(np.log(j).abs() > .65)]
        for t, x in hit.items(): d.loc[d.index < t, ["o", "h", "l", "c"]] *= x
    ix = pd.date_range(start, "2026-12-22 11:00", freq="h", tz="UTC")
    return {c: pd.DataFrame({k: v[c] for k, v in r.items()}).reindex(ix).astype(float) for c in ("o", "h", "l", "c", "qv", "tq", "fund")}
def daily(P, hour):
    """Day d runs from `hour` UTC on date d. o = open there; funding stamped at the opening hour is NOT earned by a position opened then."""
    off = pd.Timedelta(hours=hour); a = lambda x, f: getattr(x.set_axis(x.index - off).resample("D"), f)()
    o = a(P["o"], "first"); fu = P["fund"].fillna(0).shift(-1)      # stamp at hour h belongs to who held during h-1
    return dict(o=o, c=a(P["c"], "last"), qv=a(P["qv"], "sum"), tq=a(P["tq"], "sum"), fund=a(fu, "sum").where(o.notna()), ret=(o.shift(-1) / o - 1))
def book(T, d, side=8e-4, fund=True):
    T = T.fillna(0); drift = (T.shift(1) * (1 + d["ret"].shift(1).fillna(0))).fillna(0); cost = (T - drift).abs().sum(axis=1) * side
    return ((T * d["ret"].fillna(0)).sum(axis=1) - (T * d["fund"].fillna(0)).sum(axis=1) * fund - cost), cost
def legs(S, vol, q=.2, minn=15):
    rk = S.rank(axis=1, pct=True); w = 1 / vol.clip(lower=.005); L, K = w.where(rk > 1 - q), w.where(rk <= q)
    return (.5 * L.div(L.sum(axis=1), axis=0).fillna(0) - .5 * K.div(K.sum(axis=1), axis=0).fillna(0)).mul(S.notna().sum(axis=1) >= minn, axis=0)
def stat(r, n=365):
    r = r.dropna(); eq = (1 + r).cumprod()
    return f"sh {r.mean() / r.std() * n ** .5:5.2f} ann {r.mean() * n:7.1%} dd {(1 - eq / eq.cummax()).max():5.1%} n{len(r)}"
