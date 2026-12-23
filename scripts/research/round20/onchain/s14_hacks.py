"""After an exploit: DefiLlama's list of hacks (date, protocol, amount). Does the protocol's coin go on falling, or bounce, after the first day? Entry at 00:00 UTC of the day after the date (and one day later), excess over the 50-coin alt basket."""
import json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from lib import D, H, log
from web import js
from coins import T, L
import pyarrow.parquet as pq
h = js("https://api.llama.fi/hacks", D / "hacks.gz"); P = json.load(open(H.parents[1] / "round19/frontier/data/llama_protocols.json")); by = {str(p["id"]): p for p in P}; par = {}
for p in P:
    if p.get("parentProtocol") and p.get("symbol") not in (None, "-", ""): par.setdefault(p["parentProtocol"], p["symbol"])
print("hacks", len(h), {k: h[-1].get(k) for k in h[-1]}); have = {}
for f, pre in (("p4_open", "perp"), ("spotx_open", "spot")):
    for c in pq.ParquetFile(T / f"{f}.parquet").schema_arrow.names: have.setdefault(c.split(":")[-1], {})[pre] = c
E = []
for x in h:
    p = by.get(str(x.get("defillamaId"))) or {}; s = p.get("symbol"); s = par.get(p.get("parentProtocol")) if s in (None, "-", "") else s
    if not s: continue
    k = next((k for k in (s.upper() + "USDT", "1000" + s.upper() + "USDT") if k in have), None)
    if k: E.append(dict(day=pd.Timestamp(int(x["date"]), unit="s").normalize(), name=x["name"], k=k, usd=x.get("amount") or 0, chain=str(x.get("chain"))[:20], how=str(x.get("classification"))))
E = pd.DataFrame(E).drop_duplicates(["day", "k"]).sort_values("day"); print("with a coin on Binance or Bybit", len(E), E.day.min().date(), E.day.max().date()); pc = [have[k]["perp"] for k in E.k.unique() if "perp" in have[k]]; sc = [have[k]["spot"] for k in E.k.unique() if "spot" in have[k]]
o = pd.read_parquet(T / "p4_open.parquet", columns=pc).astype(float); f = pd.read_parquet(T / "p4_fund.parquet", columns=pc).astype(float); so = pd.read_parquet(T / "spotx_open.parquet", columns=sc).astype(float); sq = pd.read_parquet(T / "spotx_qv.parquet", columns=sc).astype(float)
for z in (o, f, so, sq): z.index = z.index.tz_localize(None).astype("datetime64[ns]")
fu = f.groupby(f.index.normalize()).sum(); o = o[o.index.hour == 0]; alt = pd.read_parquet(D / "alt50.parquet").alt50; alt.index = alt.index.astype("datetime64[ns]"); ai = (1 + alt.fillna(0)).cumprod().shift(1); rows = []
for e in E.itertuples():
    m = have[e.k]; use = "perp" if "perp" in m and o[m["perp"]].get(e.day + pd.Timedelta("1D"), np.nan) > 0 else "spot"; p = o[m["perp"]] if use == "perp" else so[m["spot"]] if "spot" in m else None
    if p is None: continue
    d0, d1 = p.get(e.day, np.nan), p.get(e.day + pd.Timedelta("1D"), np.nan)
    if not (d0 > 0 and d1 > 0): continue
    z = dict(day=e.day, k=e.k, name=e.name, usd=e.usd, use=use, day0=d1 / d0 - 1)
    for ent in (1, 2):
        a = p.get(e.day + pd.Timedelta(days=ent), np.nan)
        for n in (1, 3, 7, 14, 30):
            b = p.get(e.day + pd.Timedelta(days=ent + n), np.nan); i, j = ai.get(e.day + pd.Timedelta(days=ent), np.nan), ai.get(e.day + pd.Timedelta(days=ent + n), np.nan); fd = fu[m["perp"]][e.day + pd.Timedelta(days=ent):e.day + pd.Timedelta(days=ent + n - 1)].sum() if use == "perp" else 0; z[f"x{ent}_{n}"] = b / a - j / i - fd; z[f"r{ent}_{n}"] = b / a - 1 - fd
    rows.append(z)
Z = pd.DataFrame(rows); Z.to_parquet(D / "hack_events.parquet"); print("events with prices", len(Z), Z.day.dt.year.value_counts().sort_index().to_dict(), "first day move median %.1f%% mean %.1f%%" % (Z.day0.median() * 100, Z.day0.mean() * 100)); out = []
def show(lab, q):
    s = [];
    for k in ("x1_1", "x1_3", "x1_7", "x1_14", "x1_30", "x2_7"): v = q[k].dropna().clip(-.9, 1); t = v.mean() / v.std() * len(v) ** .5 if len(v) > 4 else 0; s.append(f"{k} {v.mean() * 100:+.1f}/{v.median() * 100:+.1f}% t{t:+.1f}"); out.append(dict(name=f"{lab}|{k}", note=f"t {t:.1f} n {len(v)}"))
    print(f"{lab:26s} n {len(q):3d}", " ".join(s))
show("all", Z); show("over $1M", Z[Z.usd > 1e6]); show("over $10M", Z[Z.usd > 1e7]); show("fell over 5% on the day", Z[Z.day0 < -.05]); show("fell over 15%", Z[Z.day0 < -.15]); show("did not fall", Z[Z.day0 > -.01]); show("to 2022", Z[Z.day < "2023"]); show("from 2023", Z[Z.day >= "2023"]); show("perp only", Z[Z.use == "perp"]); log("hacks", out)
