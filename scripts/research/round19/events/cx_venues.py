"""First daily candle of every coin on Coinbase, Bithumb, Upbit, Kraken (public market data): a free, dated list of new-venue listings.
Coinbase /products keeps delisted pairs, so dead ones are in; Bithumb and Upbit serve live pairs only (a survivorship limit)."""
import json, pathlib, time
import pandas as pd, requests
H = pathlib.Path(__file__).parent; s = requests.Session(); s.headers["User-Agent"] = "python-requests"
def js(u, **p):
    for k in range(5):
        r = s.get(u, params=p, timeout=30)
        if r.status_code == 200: return r.json()
        time.sleep(1.5 * (k + 1))
    return None
rows = []
def krw(name, base):
    m = [x["market"] for x in js(base + "/market/all") if x["market"].startswith("KRW-")]
    for k in m:
        to, first = None, None
        while True:
            c = js(base + "/candles/days", market=k, count=200, **({"to": to} if to else {}))
            if not c: break
            first = c[-1]["candle_date_time_utc"]; to = first + "Z" if name == "upbit" else first
            time.sleep(.12)
            if len(c) < 200: break
        rows.append((name, k[4:], first))
    print(name, len(m), flush=True)
krw("upbit", "https://api.upbit.com/v1"); krw("bithumb", "https://api.bithumb.com/v1")
pr = [p for p in js("https://api.exchange.coinbase.com/products") if p["quote_currency"] in ("USD", "USDC")]
seen = {}
for p in sorted(pr, key=lambda p: p["quote_currency"]):
    if p["base_currency"] in seen: continue
    # walk 300-day windows forward from 2015 until the first candle
    first = None
    for a in pd.date_range("2016-01-01", "2026-12-01", freq="299D"):
        c = js(f"https://api.exchange.coinbase.com/products/{p['id']}/candles", granularity=86400, start=a.isoformat(), end=(a + pd.Timedelta("298D")).isoformat()); time.sleep(.12)
        if c: first = pd.Timestamp(min(z[0] for z in c), unit="s").isoformat(); break
    seen[p["base_currency"]] = first; rows.append(("coinbase", p["base_currency"], first))
print("coinbase", len(seen))
pd.DataFrame(rows, columns=["venue", "coin", "first"]).to_csv(H / "data/venue_first.csv", index=False)
