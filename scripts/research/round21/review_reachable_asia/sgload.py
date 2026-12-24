import numpy as np, pandas as pd; from eng import *
FX = {"SGD": 1., "S$": 1., "USD": 1.35, "HKD": .17}
def load_sg(dead_loss=None, alive_only=False):
    d = pd.read_parquet(D / "sg_raw.parquet"); d = d[d.cur.isin(FX)]; nm = d.name.astype(str).str.upper()
    d = d[~nm.str.contains(r"\.ES\.| R\d*$|R-WT|\d{5}| R\d+ |(?:LTD|LIMITED|CORP|TRUST|HLDGS|HOLDINGS) \d+$| \d00$| WTS| BUY-IN|ETN|FUND\b.*\d{3}|STI ETF|\bGOLD S")]
    d["date"] = pd.to_datetime(d.date.astype(str)); d = d.sort_values(["code", "date", "value"]).drop_duplicates(["code", "date"], keep="last")
    code = d.code.astype(str); nw = (code != code.shift()) | (d.date.diff().dt.days > 90); d["k"] = nw.cumsum(); z = d.groupby("k").value.transform("max"); d = d[z > 3e4]
    if alive_only: e = d.groupby("k").date.transform("max"); d = d[e >= d.date.max() - pd.Timedelta("10D")]
    dt = pd.DatetimeIndex(np.sort(d.date.unique())); ks = np.sort(d.k.unique()); T, N = len(dt), len(ks); i = dt.get_indexer(d.date); j = np.searchsorted(ks, d.k)
    def M(x, typ=NF, fill=np.nan): a = np.full((T, N), fill, typ); a[i, j] = x; return a
    tr = ((d.vol > 0) & (d["last"] > 0)).to_numpy(); fx = d.cur.astype(str).map(FX).to_numpy(); A = {"dt": dt, "names": d.groupby("k").name.last().astype(str).to_numpy()}
    A["c"] = M(np.where(tr, d["last"], np.nan)); A["o"] = M(np.where(tr & (d.open > 0), d.open, np.nan)); A["h"] = M(np.where(tr, d.high, np.nan)); A["l"] = M(np.where(tr, d.low, np.nan)); A["val"] = M(d.value * fx); A["raw"] = A["c"].copy()
    bid, ask = M(d.bid), M(d.ask); two = (bid > 0) & (ask > 0) & (ask >= bid) & (ask < 1.6 * bid); A["can"] = two & np.isfinite(A["c"]); A["bid"], A["ask"] = bid, ask
    rem = d.rem.astype(str); xd = M(rem.str.contains("XD|XA|XCD").to_numpy(), bool, False); xs = M(rem.str.contains("XB|XE|XA|XR|XI").to_numpy(), bool, False); A["cd"] = M(rem.str.contains("CD|CA").to_numpy(), bool, False)
    f1 = lambda x: x & ~np.vstack([np.zeros((1, N), bool), x[:-1]]) & ~np.vstack([np.zeros((2, N), bool), x[:-2]]); xd, xs = f1(xd), f1(xs)
    c = ff(A["c"]); lag = np.vstack([c[:1], c[:-1]]); o = np.where((A["o"] > 0) & (abs(A["o"] / c - 1) < .3), A["o"], c); A["o"] = np.where(np.isfinite(A["c"]), o, np.nan); r = np.nan_to_num(c / lag - 1); jump = o / lag
    dv = np.where(xd & np.isfinite(A["c"]), np.clip(1 - jump, 0, .25), 0); dv = np.nan_to_num(dv); r = r + dv
    sp = (xs & (jump < .92)) | ((jump > 1.8) & (c / lag > 1.6)); r = np.where(sp, c / o - 1, r); down = np.nonzero((c / lag < .6) & ~sp & np.isfinite(A["c"]))
    A["downs"] = [(A["names"][b], str(dt[a])[:10], round(float(jump[a, b]), 3), float(A["val"][a, b])) for a, b in zip(*down)]
    pr = np.isfinite(A["c"]); row = M(1.); lastrow = T - 1 - np.isfinite(row)[::-1].argmax(0); lastpr = T - 1 - pr[::-1].argmax(0); L = np.where(lastrow - lastpr <= 30, 0., 1.) if dead_loss is None else np.full(N, dead_loss)
    A["end"] = np.where(lastrow < T - 10, lastrow + 1, T + 9); q = np.nonzero(A["end"] < T)[0]; r[A["end"][q], q] = -L[q]; A["L"] = L
    A["ret"] = np.nan_to_num(r).astype(NF); A["ret"][0] = 0; A["tr"] = np.cumprod(1 + np.maximum(A["ret"], -.9999).astype(np.float64), 0); A["xd"] = xd; A["cf"] = c; A["dv"] = dv.astype(NF)
    spr = np.where(two, (ask - bid) / ((ask + bid) / 2), .1); A["extra"] = {"spread": rsum(spr, 20), "price": c, "cd": A["cd"].astype(NF)}
    A["cost"] = tuple(np.clip(np.nan_to_num(x, nan=.05) + .0012, -.05, .4).astype(NF) for x in (ask / c - 1, 1 - bid / c)); return A
