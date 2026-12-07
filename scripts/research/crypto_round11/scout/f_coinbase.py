"""Scout 2f: Coinbase Exchange public candles depth at 1h (for a Coinbase premium series vs Binance)."""
import json
from datetime import datetime, timezone, timedelta
import probe_lib as P
C = "https://api.exchange.coinbase.com"
def win(prod, gran, start, n=300):
    s = datetime.fromisoformat(start).replace(tzinfo=timezone.utc); e = s + timedelta(seconds=gran * n)
    r = P.get(f"{C}/products/{prod}/candles", params={"granularity": gran, "start": s.isoformat(), "end": e.isoformat()}, gap=0.3)
    try:
        d = r.json()
    except Exception:
        d = None
    return (None if r is None else r.status_code), d
res = {}
for prod in ("BTC-USD", "ETH-USD", "SOL-USD"):
    for start in ("2015-01-01", "2016-01-01", "2017-01-01", "2018-01-01", "2020-01-01", "2021-01-01"):
        st, d = win(prod, 3600, start)
        ok = isinstance(d, list) and len(d) > 0
        res[f"{prod} 1h {start}"] = (st, len(d) if isinstance(d, list) else d)
        print(prod, "1h window from", start, "->", st, (len(d), datetime.fromtimestamp(min(x[0] for x in d), timezone.utc).strftime("%Y-%m-%d %H:%M")) if ok else (d if not isinstance(d, list) else "empty"), flush=True)
        if ok: break
st, d = win("BTC-USD", 86400, "2015-01-01", 300); print("BTC-USD 1d from 2015-01-01:", st, (len(d), datetime.fromtimestamp(min(x[0] for x in d), timezone.utc).strftime("%Y-%m-%d")) if isinstance(d, list) and d else d)
r = P.get(f"{C}/products/BTC-USD/candles", params={"granularity": 3600}); d = r.json() if r is not None else []
print("latest 1h candle fields [time, low, high, open, close, volume], n =", len(d), "newest", datetime.fromtimestamp(d[0][0], timezone.utc) if d else None, "sample", d[0] if d else None)
r = P.get(f"{C}/products"); d = r.json() if r is not None and r.status_code == 200 else []
print("products", len(d), "USD quote:", sum(1 for x in d if x.get("quote_currency") == "USD"), "USDT quote:", sum(1 for x in d if x.get("quote_currency") == "USDT"))
(P.OUT / "f_coinbase.json").write_text(json.dumps(res, indent=1))
