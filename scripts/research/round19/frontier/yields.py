"""Lend stablecoins where the last 30 days paid most: what the next 30 days really paid. Only pools DefiLlama still lists, so blown-up pools are missing (flatters)."""
import json, urllib.request, pandas as pd, numpy as np, concurrent.futures as cf, pathlib, time
D = pathlib.Path("data/yields"); D.mkdir(exist_ok=True); p = json.load(open("data/ll_pools.json"))["data"]
s = [x for x in p if x["stablecoin"] and x["ilRisk"] == "no" and x["exposure"] == "single" and x["count"] > 60 and (x["tvlUsd"] > 3e6 or x["count"] > 400)]
s.sort(key=lambda x: -x["count"]); print(len(p), len(s), "stable single pools")
def g(x):
    f = D / f"{x['pool']}.json"
    if f.exists(): return
    for k in range(4):
        try: f.write_bytes(urllib.request.urlopen(f"https://yields.llama.fi/chart/{x['pool']}", timeout=40).read()); return
        except Exception: time.sleep(15 * (k + 1))
with cf.ThreadPoolExecutor(3) as ex: list(ex.map(g, s[:900]))
A, T = {}, {}
for x in s[:900]:
    f = D / f"{x['pool']}.json"
    if not f.exists(): continue
    q = pd.DataFrame(json.loads(f.read_text())["data"]); i = pd.to_datetime(q.timestamp, utc=True, format="mixed").dt.normalize(); k = f"{x['project']}|{x['symbol']}|{x['chain']}|{x['pool'][:4]}"
    A[k] = pd.Series(q.apy.to_numpy(float), i).groupby(level=0).last(); T[k] = pd.Series(q.tvlUsd.to_numpy(float), i).groupby(level=0).last()
A, T = pd.DataFrame(A).sort_index(), pd.DataFrame(T).sort_index(); A.to_parquet("data/y_apy.parquet"); T.to_parquet("data/y_tvl.parquet")
A = A.clip(0, 200); print(A.shape)
for tv in (1e7, 5e7):
    for n in (3, 10):
        R = []
        for d in pd.date_range("2022-04-01", "2026-11-20", freq="30D", tz="UTC"):
            m = A.loc[d - pd.Timedelta(days=31):d - pd.Timedelta(days=1)].mean()[T.loc[:d - pd.Timedelta(days=1)].iloc[-1] > tv].dropna(); b = m.nlargest(n).index
            fwd = A.loc[d:d + pd.Timedelta(days=29), b]; R.append((d.year, m[b].mean(), fwd.fillna(0).mean().mean()))
        R = pd.DataFrame(R, columns=["y", "seen", "got"]); print(f"TVL>{tv / 1e6:.0f}M top{n}", R.groupby("y")[["seen", "got"]].mean().round(1).T.to_dict("list"), R.columns[1:].tolist())
