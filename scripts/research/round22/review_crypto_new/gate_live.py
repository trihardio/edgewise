"""Does Gate's daily row describe the day it is dated, and do hourly rows add up to it? One request at a time."""
import json, time, urllib.request, sys, numpy as np, pandas as pd
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-research-reader", "Accept": "application/json"}), timeout=30).read()
try: print("robots:", get("https://api.gateio.ws/robots.txt")[:200])
except Exception as e: print("robots:", repr(e)[:80])
B = "https://api.gateio.ws/api/v4/futures/usdt/contract_stats"; out = []
for c in ("BTC", "SOL", "PIPPIN", "LAB", "SIREN", "ICP", "H", "WIF"):
    try: d = pd.DataFrame(json.loads(get(f"{B}?contract={c}_USDT&interval=1d&limit=60"))); time.sleep(.6); h = pd.DataFrame(json.loads(get(f"{B}?contract={c}_USDT&interval=1h&limit=1000"))); time.sleep(.6)
    except Exception as e: print(c, repr(e)[:100]); continue
    for x in (d, h): x["t"] = pd.to_datetime(x.time, unit="s"); x[x.columns.difference(["t"])] = x[x.columns.difference(["t"])].apply(pd.to_numeric, errors="coerce")
    d = d.set_index("t"); h = h.set_index("t"); day = h.index.floor("D"); g = pd.DataFrame(dict(l=h.long_liq_usd.groupby(day).sum(), s=h.short_liq_usd.groupby(day).sum(), n=h.long_liq_usd.groupby(day).count(), oi_last=h.open_interest_usd.groupby(day).last(), oi_first=h.open_interest_usd.groupby(day).first(), lu_last=h.long_users.groupby(day).last(), lu_first=h.long_users.groupby(day).first()))
    j = d[["long_liq_usd", "short_liq_usd", "open_interest_usd", "long_users"]].join(g, how="inner"); j = j[j.n == 24]
    a = (j.l + j.s); b = (j.long_liq_usd + j.short_liq_usd); k = j.index[:-2]
    print(f"{c}: full days {len(j)} | hourly sum / daily row, median {float((a / b.where(b > 0)).loc[k].median()):.3f}, min {float((a / b.where(b > 0)).loc[k].min()):.3f} max {float((a / b.where(b > 0)).loc[k].max()):.3f} | last 3 daily/hourly {[round(float(q), 2) for q in (b / a.where(a > 0)).tail(3)]} | OI daily = hour 23 {float((j.open_interest_usd / j.oi_last - 1).abs().loc[k].median()):.4f}, = hour 0 {float((j.open_interest_usd / j.oi_first - 1).abs().loc[k].median()):.4f} | users = hour 23 {float((j.long_users / j.lu_last - 1).abs().loc[k].median()):.4f}, hour 0 {float((j.long_users / j.lu_first - 1).abs().loc[k].median()):.4f}")
    out.append(d.assign(coin=c))
pd.concat(out).to_parquet(sys.argv[1])
