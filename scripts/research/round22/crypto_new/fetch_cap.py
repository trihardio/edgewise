"""Coin Metrics community API: estimated market value and price of every coin of the panel, daily since 2020 (supply = value / price). Plus Grayscale's trusts by coin."""
import json, time, urllib.error, urllib.request
from base import *
B = "https://community-api.coinmetrics.io/v4/"
def g(u):
    for k in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u if u.startswith("http") else B + u, headers={"User-Agent": "paper-research-reader"}), timeout=90))
        except urllib.error.HTTPError as e:
            if e.code in (400, 403, 404): print(e.code, u[-120:], flush=True); return None
            time.sleep(10 * (k + 1))
        except OSError: time.sleep(10 * (k + 1))
f = D / "cap.parquet"; P = Pan("2023-01-01"); want = {c.lower(): c for c in P.coin}
cat = {a["asset"] for a in g("catalog-v2/asset-metrics?page_size=10000&metrics=CapMrktEstUSD")["data"] if any(m["metric"] == "CapMrktEstUSD" for m in a["metrics"])}
L = sorted(set(want) & cat); print("panel coins", len(want), "with a market value", len(L), "examples without", [want[k] for k in sorted(set(want) - cat)][:60], flush=True); r = []
for i in range(0, len(L), 8):
    u = f"timeseries/asset-metrics?assets={','.join(L[i:i+8])}&metrics=CapMrktEstUSD,PriceUSD&start_time=2020-01-01&page_size=10000&ignore_unsupported_errors=true&ignore_forbidden_errors=true"
    while u:
        q = g(u)
        if not q: break
        r += [(a["time"][:10], want[a["asset"]], float(a.get("CapMrktEstUSD") or "nan"), float(a.get("PriceUSD") or "nan")) for a in q["data"]]; u = q.get("next_page_url"); time.sleep(.8)
    if i % 80 == 0: print(i, len(r), flush=True)
x = pd.DataFrame(r, columns="t coin cap px".split()); x["t"] = pd.to_datetime(x.t); x.astype({"cap": "float32"}).to_parquet(f); print(x.shape, flush=True)
c = g("catalog-v2/institution-metrics")["data"][0]["metrics"]; names = [m["metric"] for m in c if m["metric"].split("_", 1)[1] in ("coin_per_share", "market_price", "net_asset_value", "shares_outstanding", "total_assets")]; r = []
for i in range(0, len(names), 25):
    u = f"timeseries/institution-metrics?institutions=grayscale&metrics={','.join(names[i:i+25])}&start_time=2020-01-01&page_size=10000"
    while u:
        q = g(u)
        if not q: break
        r += [(a["time"][:10], k, float(v)) for a in q["data"] for k, v in a.items() if k not in ("time", "institution") and v not in (None, "")]; u = q.get("next_page_url"); time.sleep(.8)
pd.DataFrame(r, columns="t k v".split()).assign(t=lambda d: pd.to_datetime(d.t)).to_parquet(D / "grayscale.parquet"); print("grayscale", len(r), "done", flush=True)
