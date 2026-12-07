"""Scout 2b (cont.): Bybit true depth of OI / account-ratio at 1h and 5min, an old alt, and public.bybit.com symbol count + sample row."""
import gzip, io, re, json
from datetime import datetime, timezone
import probe_lib as P
ms = lambda s: int(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp() * 1000)
iso = lambda t: datetime.fromtimestamp(int(t) / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M")
B = "https://api.bybit.com"
def probe(path, base, ts, label):
    res = {}
    for a, b in [("2020-08-01","2020-12-31"),("2021-01-01","2021-12-31"),("2022-01-01","2022-12-31"),("2023-01-01","2023-12-31"),("2024-01-01","2024-12-31"),("2025-01-01","2025-12-31")]:
        r = P.get(B + path, params=dict(base, startTime=ms(a), endTime=ms(b), limit=200), gap=0.15)
        try:
            L = r.json()["result"]["list"]
        except Exception:
            L = []
        res[a[:4]] = (iso(min(int(x[ts]) for x in L)) + " .. " + iso(max(int(x[ts]) for x in L))) if L else "none"
    print(label, res, flush=True)
    return res
o = {}
o["oi_1h_BTC"] = probe("/v5/market/open-interest", {"category":"linear","symbol":"BTCUSDT","intervalTime":"1h"}, "timestamp", "OI 1h BTCUSDT (window ranges, 200 rows max)")
o["oi_5min_BTC"] = probe("/v5/market/open-interest", {"category":"linear","symbol":"BTCUSDT","intervalTime":"5min"}, "timestamp", "OI 5min BTCUSDT")
o["ratio_1h_BTC"] = probe("/v5/market/account-ratio", {"category":"linear","symbol":"BTCUSDT","period":"1h"}, "timestamp", "ratio 1h BTCUSDT")
o["ratio_5min_BTC"] = probe("/v5/market/account-ratio", {"category":"linear","symbol":"BTCUSDT","period":"5min"}, "timestamp", "ratio 5min BTCUSDT")
o["oi_1d_GALA"] = probe("/v5/market/open-interest", {"category":"linear","symbol":"GALAUSDT","intervalTime":"1d"}, "timestamp", "OI 1d GALAUSDT")
# public.bybit.com
r = P.get("https://public.bybit.com/trading/")
syms = re.findall(r'href="([^"/]+)/"', r.text) if r is not None and r.status_code == 200 else []
print("public.bybit.com/trading symbol dirs:", len(syms), syms[:5], "... GALAUSDT in:", "GALAUSDT" in syms, flush=True)
r = P.get("https://public.bybit.com/trading/BTCUSDT/")
print("listing line sample:", re.findall(r'<a href="BTCUSDT2020-03-25.csv.gz">.*', r.text)[:1])
r = P.get("https://public.bybit.com/trading/BTCUSDT/BTCUSDT2020-03-25.csv.gz")
t = gzip.decompress(r.content).decode().splitlines()
print("trading sample: gz", len(r.content), "B, rows", len(t)-1, t[0], "|", t[1])
r = P.get("https://public.bybit.com/trading/BTCUSDT/BTCUSDT2026-12-01.csv.gz", gap=0.3)
print("recent day gz bytes", len(r.content))
r = P.get("https://public.bybit.com/spot/")
print("spot dir:", re.findall(r'href="([^"]+)"', r.text)[:6] if r is not None else None)
(P.OUT / "b2_bybit.json").write_text(json.dumps({**o, "trading_symbol_dirs": len(syms)}, indent=1))
