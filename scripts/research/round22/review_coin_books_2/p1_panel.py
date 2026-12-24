"""Reviewer's own panel from raw files, 2021-11 to 2026-12-23: 4-hour opens and dollar volume, funding by 04:00-to-04:00 day, monthly members,
long/short ratios of Binance, Gate, OKX and Bybit indexed by the UTC day whose close they describe. Written before the lab's code was opened."""
import json, re, sys
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq
H = Path(__file__).resolve().parent; ROOT = H.parents[3]; RS = ROOT / "scripts/research"
V, L, T, MV = ROOT / "data/cache/binance_vision", RS / "round20/insider_crypto/data", RS / "round19/trend/data", RS / "round21/more_venues/data"
grid = pd.date_range("2021-11-01", "2026-12-23 12:00", freq="4h"); days = pd.date_range("2021-11-01", "2026-12-23")
strip = lambda c: re.sub(r"^1(?:000)+", "", c[:-4])
def naive(x):
    if x.index.tz is not None: x.index = x.index.tz_convert(None)
    return x

O, Q, X = {}, {}, {}
for p in sorted((V / "perp_1h").glob("*USDT.parquet")):
    x = naive(pd.read_parquet(p, columns=["open", "close", "quote_volume"])); x = x[(x.index >= grid[0]) & (x.open > 0)]
    if not len(x): continue
    O[p.stem] = x.open[x.index.hour % 4 == 0].reindex(grid).astype("float32")
    Q[p.stem] = x.quote_volume.groupby(x.index.floor("4h")).sum().reindex(grid).astype("float32")
    X[p.stem] = (x.index[-1], float(x.close.iloc[-1]))           # last bar on disk and its close
O, Q = pd.DataFrame(O), pd.DataFrame(Q); have = set(pq.ParquetFile(T / "p4_open.parquet").schema_arrow.names)
extra = [c[8:] for c in have if c.startswith("binance:") and c.endswith("USDT") and c[8:] not in O]
print("raw coins", O.shape[1], "in the 4h table only", extra[:10], len(extra), "raw not in 4h", [c for c in O if f"binance:{c}" not in have][:12])
O = O.reindex(columns=[*O, *extra]); Q = Q.reindex(columns=O.columns)
for k in ("open", "qv"):
    cols = [f"binance:{c}" for c in O if f"binance:{c}" in have]
    a = naive(pd.read_parquet(T / f"p4_{k}.parquet", columns=cols)).rename(columns=lambda c: c[8:]).reindex(index=grid, columns=O.columns).astype("float32")
    x = O if k == "open" else Q; both = x.notna() & a.notna() & (x > 0)
    print(k, "cells both", int(both.sum().sum()), "off by 0.1%", int(((a[both] / x[both] - 1).abs() > 1e-3).sum().sum()), "table only before Nov 2026", int((x.isna() & (a > 0))[:"2026-10-31 20:00"].sum().sum()))
    b = pd.read_parquet(L / f"dec_{k}.parquet").reindex(index=grid, columns=O.columns).astype("float32")
    d = (b / a - 1).abs().stack(); print("  overlap table and December pull", len(d), "off", int((d > 1e-3).sum()))
    y = x.combine_first(a.where(a > 0)).combine_first(b.where(b > 0)).reindex(columns=O.columns).astype("float32")
    if k == "open": O2 = y
    else: Q2 = y
O, Q = O2, Q2
# month members
m = Q.resample("MS").sum(min_count=1); M = pd.DataFrame(False, days, O.columns)
for t in m.index[1:]: M.loc[(days >= t) & (days < t + pd.offsets.MonthBegin()), m.loc[t - pd.offsets.MonthBegin()].nlargest(100).index] = True
# funding: a stamp in (04:00 d, 04:00 d+1] is paid by who holds after the 04:00 trade of day d
F, nof = pd.DataFrame(0.0, days, O.columns, dtype="float32"), []
def day4(ix): return (ix.round("min") - pd.Timedelta(hours=4, minutes=1)).floor("D")
for c in O:
    s = [naive(pd.read_parquet(p))["rate"] for d in ("funding_archive", "funding") if (p := V / d / f"{c}.parquet").exists()]
    if not s: nof.append(c); continue
    s = pd.concat(s); s.index = s.index.round("min"); s = s[~s.index.duplicated()]; F[c] = s.groupby(day4(s.index)).sum().reindex(days).fillna(0).astype("float32")
print("no raw funding file", len(nof), [c for c in nof if M[c].any()][:20])
a = naive(pd.read_parquet(T / "p4_fund.parquet", columns=[c for c in cols])).rename(columns=lambda c: c[8:]).astype("float32")
# p4_fund is stamped by the 4h bar that pays it: bar 04:00..08:00 is the first of the day
a = a.groupby((a.index - pd.Timedelta(hours=4)).floor("D")).sum().reindex(index=days, columns=O.columns).fillna(0)
cut = days < "2026-10-31"; ff = (F - a).abs()
print("funding days that differ by over 2 bp before Nov 2026", int((ff[cut] > 2e-4).sum().sum()), "of", int((F[cut] != 0).sum().sum()), "corr", round(float(np.corrcoef(F[cut].to_numpy().ravel(), a[cut].to_numpy().ravel())[0, 1]), 4))
for c in nof: F.loc[cut, c] = a.loc[cut, c]
b = naive(pd.read_parquet(L / "dec_fund.parquet")); b = b.groupby(day4(b.index)).sum().reindex(index=days, columns=O.columns).fillna(0)
nov = (days >= "2026-10-31") & (days < "2026-11-30"); dec = days >= "2026-11-30"
F.loc[nov] = a.loc[nov].astype("float32"); F.loc[dec] = b.loc[dec].astype("float32")
print("funding abs mean by month", {str(k)[:7]: round(float(v) * 1e4, 2) for k, v in F.where(M).abs().mean(axis=1).groupby(days.to_period("M")).mean()[-4:].items()})
keep = [c for c in O if M[c].any()]; print("ever a member", len(keep), "odd names", [c for c in keep if re.search("XAU|XAG|TSLA|MSTR|NVDA|COIN|SPY|QQQ|DOM|DEFI|FOOTBALL|BLUEBIRD|AAPL|HOOD|INTC|CL|EWY|SNDK|MU", c)])
O, Q, F, M = O[keep], Q[keep], F[keep], M[keep]
last = pd.Series({c: X[c][1] if c in X and X[c][0] < pd.Timestamp("2026-10-31 20:00") else np.nan for c in keep}, dtype="float64")
last_t = pd.Series({c: X[c][0] if c in X else pd.NaT for c in keep})
# ratios
R = {}
def put(ex, k, frame): R[f"{ex}_{k}"] = frame.reindex(index=days, columns=keep).astype("float32")
B = {k: {} for k in ("ttp", "tta", "ls")}
for c in keep:
    p = ROOT / f"data/cache/round11_positioning/binance_daily/{c}.parquet"
    if p.exists():
        x = pd.read_parquet(p, columns=["day", "last_ts", "ttp_last", "tta_last", "ls_last"]); x.index = pd.to_datetime(x.day)
        for k in B: B[k][c] = x[f"{k}_last"]
B = {k: pd.DataFrame(v) for k, v in B.items()}
met = pd.read_json(L / "met.jsonl", lines=True); met["day"] = pd.to_datetime(met.day); print("met.jsonl", met.shape, list(met.columns)[:9], met.day.min(), met.day.max())
d = pd.read_parquet(L / "dec_ratio.parquet"); d["day"] = d.t - pd.Timedelta(days=1)           # the live endpoint stamps a day with its end
for k in B:
    a, z = met.pivot_table(index="day", columns="sym", values=k), d[d.col == k].pivot_table(index="day", columns="sym", values="v")
    j = pd.concat([a.stack().rename("a"), z.stack().rename("z")], axis=1).dropna(); w = pd.concat([a.stack().rename("a"), z.shift(1, freq="D").stack().rename("z")], axis=1).dropna()
    print("binance", k, "archive v live, same close", len(j), "median gap", round(float((j.a / j.z - 1).abs().median()), 5), "one day off", round(float((w.a / w.z - 1).abs().median()), 5))
    put("B", k, a.combine_first(z).combine_first(B[k]))
g = {k: {} for k in B}; ok = {k: {} for k in B}
for c in keep:
    p = next((q for q in (L / f"gate/{strip(c)}.parquet", MV / f"gstat/{strip(c)}.parquet") if q.exists()), None)
    if p is not None:
        x = pd.read_parquet(p).drop_duplicates("t").set_index("t")
        for k, n in (("ttp", "top_lsr_size"), ("tta", "top_lsr_account"), ("ls", "lsr_account")): g[k][c] = pd.to_numeric(x[n], errors="coerce")
    p = next((q for q in (L / f"okx/{strip(c)}.parquet", MV / f"okx/{strip(c)}.parquet") if q.exists()), None)
    if p is not None:
        x = pd.read_parquet(p)
        for k, y in x.groupby("col"): ok[k][c] = pd.to_numeric(y.drop_duplicates("t").set_index("t").v, errors="coerce")
for k in B: put("G", k, pd.DataFrame(g[k]))
raw = {k: pd.DataFrame(v).sort_index() for k, v in ok.items()}; CUT = pd.Timestamp("2026-08-12")
for k, x in raw.items():
    a, z = x[x.index <= CUT].copy(), x[x.index > CUT]; a.index = a.index - pd.Timedelta(days=1); y = pd.concat([a, z]); put("O", k, y[~y.index.duplicated(keep="last")])
R["Oraw_ls"] = raw["ls"].reindex(index=days, columns=keep).astype("float32"); R["Oraw_ttp"] = raw["ttp"].reindex(index=days, columns=keep).astype("float32")
y = {}
for c in keep:
    p = ROOT / f"data/cache/round11_positioning/bybit/{c}.parquet"
    if p.exists(): x = naive(pd.read_parquet(p, columns=["buy", "sell"])); y[c] = (x.buy / x.sell).where(x.sell > 0)
y = pd.DataFrame(y); print("bybit stamps", y.index[[0, -1]].tolist(), "hours", sorted(set(y.index.hour))); R["Yraw_ls"] = y.reindex(index=days, columns=keep).astype("float32")
y.index = y.index - pd.Timedelta(days=1); put("Y", "ls", y)
for k, v in R.items(): R[k] = v.where(v > 0)
mm = M.to_numpy(); print("share of member days with a value"); print(pd.DataFrame({k: pd.Series((v.notna().to_numpy() & mm).sum(1) / mm.sum(1).clip(1), days).groupby(days.year).mean() for k, v in R.items()}).round(2).T.to_string())
np.savez_compressed(H / "data/panel.npz", grid=grid.values, days=days.values, coins=np.array(keep), O=O.to_numpy(), F=F.to_numpy(), M=mm, last=last.to_numpy(), last_t=last_t.to_numpy("datetime64[s]"), **{k: v.to_numpy() for k, v in R.items()})
