"""Scout 2d: Hyperliquid public info API (POST https://api.hyperliquid.xyz/info) depth of candles and funding history; first daily candle of
every perp = its listing date (one request each). Default client identity, 4 requests a second at most."""
import json
from datetime import datetime, timezone
import probe_lib as P
iso = lambda t: datetime.fromtimestamp(int(t) / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M")
U = "https://api.hyperliquid.xyz/info"
def post(body, gap=0.3):
    r = P.get(U, method="POST", json_body=body, gap=gap)
    try:
        return r.status_code, r.json()
    except Exception:
        return (None if r is None else r.status_code), None
out = {}
st, meta = post({"type": "meta"})
uni = meta["universe"] if meta else []
out["n_perps"] = len(uni); print("meta status", st, "perps", len(uni), "fields", sorted(uni[0].keys()) if uni else None, "delisted flagged:", sum(1 for u in uni if u.get("isDelisted")), flush=True)
st, mc = post({"type": "metaAndAssetCtxs"})
print("metaAndAssetCtxs", st, "ctx fields", sorted(mc[1][0].keys()) if mc else None, flush=True)
for iv, n in (("1h", 5000), ("1d", 5000), ("15m", 5000), ("1m", 5000)):
    st, c = post({"type": "candleSnapshot", "req": {"coin": "BTC", "interval": iv, "startTime": 0, "endTime": 1796688000000}})
    print("candleSnapshot BTC", iv, st, len(c) if c else c, (iso(c[0]["t"]), iso(c[-1]["t"])) if c else None, "fields", sorted(c[0].keys()) if c else None, flush=True)
    out[f"candle_BTC_{iv}"] = {"rows": len(c) if c else 0, "first": iso(c[0]["t"]) if c else None, "last": iso(c[-1]["t"]) if c else None}
st, fh = post({"type": "fundingHistory", "coin": "BTC", "startTime": 0})
print("fundingHistory BTC startTime=0", st, len(fh) if fh else fh, (iso(fh[0]["time"]), iso(fh[-1]["time"]), fh[0]) if fh else None, flush=True)
# listing dates: first 1d candle per perp
rows = []
for u in uni:
    st, c = post({"type": "candleSnapshot", "req": {"coin": u["name"], "interval": "1d", "startTime": 0, "endTime": 1796688000000}}, gap=0.25)
    rows.append({"coin": u["name"], "maxLeverage": u.get("maxLeverage"), "isDelisted": u.get("isDelisted", False), "first_1d_candle": iso(c[0]["t"])[:10] if c else None,
                 "last_1d_candle": iso(c[-1]["t"])[:10] if c else None, "n_1d": len(c) if c else 0})
(P.OUT / "hl_listing_dates.json").write_text(json.dumps(rows))
import collections
yr = collections.Counter((r["first_1d_candle"] or "none")[:4] for r in rows)
print("first-candle year counts:", dict(sorted(yr.items())))
print("earliest:", sorted((r["first_1d_candle"], r["coin"]) for r in rows if r["first_1d_candle"])[:4], "max 1d rows", max(r["n_1d"] for r in rows))
