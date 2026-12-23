"""Reviewer's own panel for Big Money Lean: 04:00 UTC opens, funding, monthly members and the three ratios of Binance and Gate."""
import json, re
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
ROOT = H.parents[3]
V, L = ROOT / "data/cache/binance_vision", H.parent / "insider_crypto/data"
T = ROOT / "scripts/research/round19/trend/data"
grid = pd.date_range("2022-10-01", "2026-12-23 12:00", freq="4h")


def naive(x):
    x = x.copy()
    x.index = x.index.tz_localize(None) if x.index.tz is not None else x.index
    return x


# prices and volume: raw 1h bars to October 2026, then the round 19 panel (November) and the lab's API pull (December)
O, Q = {}, {}
for p in sorted((V / "perp_1h").glob("*USDT.parquet")):
    x = naive(pd.read_parquet(p, columns=["open", "quote_volume"]))
    x = x[x.index >= grid[0]]
    if len(x):
        O[p.stem] = x.open[x.index.hour % 4 == 0].reindex(grid).astype("float32")
        Q[p.stem] = x.quote_volume.groupby(x.index.floor("4h")).sum().reindex(grid).astype("float32")
O, Q = pd.DataFrame(O), pd.DataFrame(Q)
import pyarrow.parquet as pq
have = set(pq.ParquetFile(T / "p4_open.parquet").schema_arrow.names)
print("raw coins not in the round 19 panel", [c for c in O if f"binance:{c}" not in have][:20])
cols = [f"binance:{c}" for c in O if f"binance:{c}" in have]
raw = {}
for k, X in (("open", O), ("qv", Q)):
    a = naive(pd.read_parquet(T / f"p4_{k}.parquet", columns=cols)).rename(columns=lambda c: c[8:]).reindex(index=grid, columns=O.columns)
    both = X.notna() & a.notna() & (X != 0)
    raw[k] = (int(both.sum().sum()), float(((a[both] / X[both] - 1).abs() > 1e-3).sum().sum()), int((X.notna() & a.isna()).sum().sum()), int((X.isna() & a.notna()).sum().sum()))
    b = pd.read_parquet(L / f"dec_{k}.parquet").reindex(grid)
    y = X.combine_first(a).combine_first(b)
    if k == "open":
        O = y.astype("float32")
    else:
        Q = y.astype("float32")
print("raw 1h bars vs round 19 panel: cells both, off by 0.1%, only raw, only panel", raw)

# funding from the raw archive files, stamp t is paid by whoever held just before t
F = pd.DataFrame(0.0, grid, O.columns, dtype="float32")
nof = []
for c in O:
    s = [naive(pd.read_parquet(p))["rate"] for d in ("funding_archive", "funding") if (p := V / d / f"{c}.parquet").exists()]
    if not s:
        nof.append(c)
        continue
    s = pd.concat(s)
    s.index = s.index.round("min")
    s = s[~s.index.duplicated()]
    s.index = (s.index - pd.Timedelta(minutes=1)).floor("4h")
    F[c] = s.groupby(level=0).sum().reindex(grid).fillna(0).astype("float32")
a = naive(pd.read_parquet(T / "p4_fund.parquet", columns=[c for c in cols])).rename(columns=lambda c: c[8:]).reindex(index=grid, columns=O.columns)
cut = grid < "2026-11-01"
d = (F[cut] - a[cut].fillna(0)).abs()
print("coins without a raw funding file", len(nof), nof[:10], "| funding cells that differ from the panel by over 1bp", int((d > 1e-4).sum().sum()), "of", int((F[cut] != 0).sum().sum()))
F.loc[~cut] = a.loc[~cut].combine_first(F.loc[~cut])
b = pd.read_parquet(L / "dec_fund.parquet")
b.index = (b.index - pd.Timedelta(minutes=1)).floor("4h")
b = b.groupby(level=0).sum().reindex(columns=O.columns)
dec = grid[grid >= "2026-12-01"]
F.loc[dec] = b.reindex(dec).fillna(0).astype("float32")

np.savez_compressed(H / "data/full.npz", grid=grid.values, coins=np.array(list(O)), O=O.to_numpy("float32"), Q=Q.to_numpy("float32"), F=F.to_numpy("float32"))

# members of a month: 100 largest by dollar volume of the calendar month before
m = Q.resample("MS").sum(min_count=1)
mem = {str(t.date())[:7]: set(m.loc[t - pd.offsets.MonthBegin()].nlargest(100).index) for t in m.index[1:]}
old = json.loads((V / "perp_members_100.json").read_text())
print("members equal to round 11's list, by month", [len(mem[k] & set(old[k])) for k in list(mem) if k in old][-26:])

# ratios
days = pd.date_range("2022-11-01", "2026-12-22")
B = {k: {} for k in ("ttp", "tta", "ls")}
for p in (ROOT / "data/cache/round11_positioning/binance_daily").glob("*USDT.parquet"):
    x = pd.read_parquet(p, columns=["day", "ttp_last", "tta_last", "ls_last"]).set_index("day")
    x.index = pd.to_datetime(x.index)
    for k in B:
        B[k][p.stem] = x[k + "_last"].reindex(days)
B = {k: pd.DataFrame(v).reindex(columns=O.columns) for k, v in B.items()}
j = pd.read_json(L / "met.jsonl", lines=True)
j["day"] = pd.to_datetime(j.day)
for k in B:
    B[k] = j.pivot_table(index="day", columns="sym", values=k).reindex(index=days, columns=O.columns).combine_first(B[k])
strip = {c: re.sub(r"^1(?:000)+", "", c[:-4]) for c in O}
G = {k: {} for k in B}
for c in O:
    p = L / f"gate/{strip[c]}.parquet"
    if p.exists():
        x = pd.read_parquet(p).set_index("t")
        x = x[~x.index.duplicated()]
        for k, n in (("ttp", "top_lsr_size"), ("tta", "top_lsr_account"), ("ls", "lsr_account")):
            G[k][c] = pd.to_numeric(x[n], errors="coerce").reindex(days)
G = {k: pd.DataFrame(v).reindex(columns=O.columns) for k, v in G.items()}
M = pd.DataFrame(False, days, O.columns)
for t in days:
    M.loc[t, sorted(mem[str(t.date())[:7]])] = True
keep = [c for c in O if M[c].any()]
print("coins ever a member", len(keep))
for y in (2023, 2024, 2025, 2026):
    w = M.index.year == y
    n = M[w].sum().sum()
    print(y, "member days", int(n), "with Binance", round(float((M & B["ttp"].notna())[w].sum().sum() / n), 3), "with Gate", round(float((M & G["ttp"].notna())[w].sum().sum() / n), 3))
np.savez_compressed(H / "data/panel.npz", grid=grid.values, days=days.values, coins=np.array(keep), O=O[keep].to_numpy("float32"), Q=Q[keep].to_numpy("float32"), F=F[keep].to_numpy("float32"),
                    M=M[keep].to_numpy(), **{f"B_{k}": B[k][keep].to_numpy("float32") for k in B}, **{f"G_{k}": G[k][keep].to_numpy("float32") for k in G})
