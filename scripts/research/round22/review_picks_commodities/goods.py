"""Reviewer's own goods-in-store facts from raw weekly files. High = tight = expected to rise. Known: inspections 12 days after the week, sales 8, gas storage 7 days after the Friday, LME stock the next day; shutdown weeks later."""
import numpy as np, pandas as pd
from pathlib import Path
S = Path(__file__).resolve().parents[2]
def put(s, ix, lag, late=()):
    d = pd.Series(s.index + pd.Timedelta(days=lag), s.index)
    for a, b in late: m = (s.index >= a) & (d < b).to_numpy(); d[m] = pd.Timestamp(b)
    o = pd.Series(s.to_numpy(), d.to_numpy()); o = o[~o.index.duplicated(keep="last")].sort_index(); return o.reindex(o.index.union(ix)).ffill(limit=60).reindex(ix)
def season(w, n):  # sum of n weeks against the same n weeks of the three years before
    a = w.rolling(n).sum(); b = sum(a.shift(52 * k) for k in (1, 2, 3)) / 3; return np.log((a.clip(lower=1)) / b.clip(lower=1)).clip(-1, 1)
SH = [("2013-09-25", "2013-10-31"), ("2018-12-18", "2019-03-08"), ("2025-09-24", "2025-12-15")]
def goods(ix, cols):
    F = {}; I = pd.read_parquet(S / "round21/physical_weekly/data/insp.parquet"); I["date"] = pd.to_datetime(I.date); I = I.groupby(["date", "grain"]).mt.sum().unstack().asfreq("7D").fillna(0)
    E = pd.read_parquet(S / "round21/physical_weekly/data/sales.parquet"); E["date"] = pd.to_datetime(E.date); num = lambda k: pd.to_numeric(E[k], errors="coerce").fillna(0)
    E["t"] = num("outsalescmy") + num("outsalesnmy"); E["x"] = num("wkexportscmy"); E["n"] = num("netsalescmy") + num("netsalesnmy"); G = {k: E.groupby(["date", "commodity"])[k].sum().unstack().asfreq("7D").ffill(limit=2) for k in "txn"}
    M = dict(CORN=("CORN", "Corn"), SOYBEAN=("SOYBEANS", "Soybeans"), WHEAT=("WHEAT", "Wheat"), REDWHEAT=("WHEAT", "Wheat"))
    mk = lambda d: pd.DataFrame(d, index=ix).reindex(columns=cols)
    for n in (4, 13, 26): F[f"inspections {n}w"] = mk({c: put(season(I[a], n), ix, 12) for c, (a, b) in M.items()})
    for n in (4, 13, 26): F[f"sales {n}w"] = mk({c: put(season(G["n"][b].clip(lower=0), n), ix, 8, SH) for c, (a, b) in M.items()})
    F["sales outstanding"] = mk({c: put(season(G["t"][b], 1), ix, 8, SH) for c, (a, b) in M.items()})
    g = pd.read_parquet(S / "round20/macro_new/data/ngs.parquet"); s = g.iloc[:, -1].astype(float); d = pd.read_parquet(S / "round20/macro_new/data/cpc_dd.parquet"); print("gas", len(s), s.index[0], s.iloc[-1])
    h = d[d.file == "UtilityGas.Heating"].groupby("day").v.mean(); c = d[d.file == "Population.Cooling"].groupby("day").v.mean(); wk = lambda z: z.rolling(7).sum().reindex(s.index)
    ch = s.diff(); X = pd.DataFrame(dict(a=1., h=wk(h), c=wk(c))); e = pd.Series(np.nan, s.index)
    for i in range(104, len(s)):
        a = slice(max(1, i - 260), i); m = X.iloc[a].notna().all(axis=1) & ch.iloc[a].notna(); b = np.linalg.lstsq(X.iloc[a][m], ch.iloc[a][m], rcond=None)[0]; e.iloc[i] = ch.iloc[i] - X.iloc[i] @ b
    for n in (4, 13): F[f"gas against weather {n}w"] = mk({"GAS_US": put((-e.rolling(n).sum() / (e.rolling(156, min_periods=52).std() * n ** .5)).clip(-2, 2) / 2, ix, 6)})
    l = pd.read_parquet(S / "round20/macro_new/data/lme.parquet"); k = np.log(l[("Cu", "stock")].dropna())
    for n in (63, 126): F[f"copper stock {n}d"] = mk({"COPPER": put((-(k - k.shift(n)) / .5).clip(-1, 1), ix, 1)})
    return F
