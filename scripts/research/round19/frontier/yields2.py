"""Stablecoin lending rotation with the coin's own price marked in and out, so a broken peg is a loss. Monthly, ten pools, 0.15% moved money a switch, one day late."""
import json, urllib.request, pandas as pd, numpy as np, time
A, T = pd.read_parquet("data/y_apy.parquet").clip(0, 200), pd.read_parquet("data/y_tvl.parquet"); p = {f"{x['project']}|{x['symbol']}|{x['chain']}|{x['pool'][:4]}": x for x in json.load(open("data/ll_pools.json"))["data"]}
cache = {}
def px(k, t):
    u = (p[k].get("underlyingTokens") or [None])[0]; ch = p[k]["chain"].lower()
    if not u: return np.nan
    ch = {"avalanche": "avax", "binance": "bsc", "gnosis": "xdai", "op mainnet": "optimism"}.get(ch, ch); key = (f"{ch}:{u}", int(t.timestamp()))
    if key not in cache:
        for j in range(3):
            try: cache[key] = json.loads(urllib.request.urlopen(f"https://coins.llama.fi/prices/historical/{key[1]}/{urllib.request.quote(key[0], safe=':')}?searchWidth=12h", timeout=30).read())["coins"].get(key[0], {}).get("price", np.nan); break
            except Exception: time.sleep(2); cache[key] = np.nan
    return cache[key]
def run(tv, n, cap=1e9):
    R, names, held = {}, {}, []
    for d in pd.date_range("2022-04-01", "2026-11-22", freq="30D", tz="UTC"):
        t0 = T.loc[:d - pd.Timedelta(days=2)].iloc[-1]; m = A.loc[d - pd.Timedelta(days=32):d - pd.Timedelta(days=2)].mean()[(t0 > tv)].dropna(); m = m[m < cap]; b = m.nlargest(n).index; g = 0
        for k in b:
            x, y = px(k, d), px(k, d + pd.Timedelta(days=30)); pr = y / x if np.isfinite(x) and np.isfinite(y) and x > 0 else 1.; pr = pr if .5 < x < 1.6 else 1.
            g += ((1 + A.loc[d:d + pd.Timedelta(days=29), k].fillna(0).mean() / 100) ** (30 / 365) * min(pr, 1.02) - 1) / n
            if pr < .97: names[(str(d.date()), k)] = round(pr, 3)
        g -= .0015 * len(set(b) - set(held)) / n; held = b; R[d] = g
    return pd.Series(R), names, held
for tv, n in ((5e7, 10), (1e7, 10), (1e7, 25)):
    r, nm, h = run(tv, n); y = r.groupby(r.index.year).apply(lambda x: (1 + x).prod() - 1); eq = (1 + r).cumprod()
    print(f"TVL>{tv / 1e6:.0f}M top{n}", (y * 100).round(1).to_dict(), "cagr", round((eq.iloc[-1] ** (365 / 30 / len(r)) - 1) * 100, 1), "dd", round((1 - eq / eq.cummax()).max() * 100, 1), "peg losses", len(nm), list(nm.items())[:4]); r.to_csv(f"data/yield_{int(tv / 1e6)}_{n}.csv"); print("  now:", [k[:34] for k in h][:6])
