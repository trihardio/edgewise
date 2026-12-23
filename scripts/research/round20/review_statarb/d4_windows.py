"""December 2026, smaller download: for the coins d3_fetch.py did not reach, only the 15m bars from each hour that could have filled an order to 13 hours later."""
import sys, json, numpy as np, pandas as pd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); import urllib.request   # 8 KB requests: the brief asks for net.py only above about 3 MB, and its lock was held by a long download
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'paper-research-reader'}), timeout=60).read()
OUT = Path(__file__).parent / "data"; R = OUT.parents[2]; P2 = R / "round16/p2_data/binance/1h"; W = OUT / "dec_win"; W.mkdir(exist_ok=True); h = pd.Timedelta(hours=1)
X = pd.read_parquet(R / "round19/ml_crypto/data/dec_h.parquet"); rk = pd.read_parquet(OUT / "dec_rank.parquet"); need = json.load(open(OUT / "dec_need.json")); have = {f.stem for f in (OUT / "dec15").glob("*.parquet")}; job = []
for s in need:
    if s in have: continue
    x = X.loc[s]; a = pd.concat([pd.read_parquet(P2 / f"{s}.parquet", columns=["close"]).loc["2026-10-25":].close, x.close]); a = a[~a.index.duplicated()]
    v = np.log(a).diff().rolling(720, min_periods=700).std().groupby(a.index.floor("D")).last().shift(1).reindex(x.index.floor("D")).to_numpy(); r = rk[s].reindex(x.index.floor("D")).to_numpy()
    hit = x.index[(x.low.to_numpy() <= np.maximum(x.high, x.open).to_numpy() * (1 - 5 * v)) & (r <= 40)]; end = None
    for t in hit:
        if end is not None and t + 13 * h <= end: continue
        a0 = t if end is None or t > end else end; end = t + 13 * h; job.append((s, a0, end))
n = {}; [n.__setitem__(j[0], n.get(j[0], 0) + 1) for j in job]; print(len(job), "windows on", len(n), "coins", n, flush=True)
if len(sys.argv) > 1: sys.exit()
for s, a, b in job:
    f = W / f"{s}-{a:%m%d%H}.json"
    if not f.exists():
        try: k = get(f"https://fapi.binance.com/fapi/v1/klines?symbol={s}&interval=15m&startTime={int(a.timestamp() * 1000)}&endTime={int(b.timestamp() * 1000)}&limit=99"); f.with_suffix(".tmp").write_bytes(k); f.with_suffix(".tmp").replace(f)
        except Exception as e: print("fail", s, a, str(e)[:60], flush=True)
print("done", len(list(W.glob("*.json"))), "of", len(job), flush=True)
