import json, time, urllib.request, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"
def get(u): return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-research-reader"}), timeout=30).read())
B = "https://api.gateio.ws/api/v4/futures/usdt/contract_stats"; R = {}
old = pd.read_parquet(D / "gate.parquet"); old = old.assign(v=old.long_liq_usd + old.short_liq_usd).pivot_table(index="t", columns="coin", values="v", aggfunc="last")
for c in ("BTC", "ETH", "SOL", "WIF", "PIPPIN", "LAB", "H", "DOGE", "ADA", "SUI"):
    h = pd.DataFrame(get(f"{B}?contract={c}_USDT&interval=1h&limit=1000")); time.sleep(.6); h["t"] = pd.to_datetime(h.time, unit="s")
    v = (h.long_liq_usd.astype(float) + h.short_liq_usd.astype(float)).groupby(h.t.dt.floor("D")).agg(["sum", "count"]); v = v[v["count"] == 24]["sum"]; R[c] = old[c].reindex(v.index) / v.where(v > 1000)
R = pd.DataFrame(R); m = R.median(axis=1); print("daily row (file on disk) / sum of hours, median of ten coins, days under 0.9 or over 1.1:"); print(m[(m < .9) | (m > 1.1)].round(2).to_dict()); print("all days", len(m), "median", round(m.median(), 3))
