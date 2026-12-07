"""Scout 2c: OKX public rubik stats / funding / liquidation history depth (www.okx.com, default client identity)."""
import json
from datetime import datetime, timezone
import probe_lib as P
iso = lambda t: datetime.fromtimestamp(int(t) / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M")
O = "https://www.okx.com"
out = {}
def depth(path, base, label, maxpages=40, tskey=0, limit_param=None):
    """Walk backwards with `end` (older) until empty; report rows, oldest, newest, status."""
    end, rows, pages, newest, oldest, st, msg = None, 0, 0, None, None, None, None
    while pages < maxpages:
        p = dict(base)
        if end: p["end"] = end
        r = P.get(O + path, params=p, gap=0.25)
        st = None if r is None else r.status_code
        if r is None or r.status_code != 200:
            msg = (r.text[:120] if r is not None else "ERR"); break
        j = r.json()
        if j.get("code") != "0":
            msg = j.get("code") + ":" + j.get("msg", "")[:80]; break
        d = j["data"]
        if not d: break
        ts = [int(x[tskey]) if isinstance(x, list) else int(x["ts"]) for x in d]
        rows += len(d); pages += 1
        newest = max(ts) if newest is None else max(newest, max(ts)); oldest = min(ts)
        if len(d) < 2: break
        end = str(min(ts) - 1)
    res = {"status": st, "rows": rows, "pages": pages, "newest": iso(newest) if newest else None, "oldest": iso(oldest) if oldest else None, "msg": msg, "maxpages_hit": pages >= maxpages}
    out[label] = res; print(label, res, flush=True)
depth("/api/v5/rubik/stat/contracts/open-interest-volume", {"ccy": "BTC", "period": "1D"}, "rubik OI+volume BTC 1D")
depth("/api/v5/rubik/stat/contracts/long-short-account-ratio", {"ccy": "BTC", "period": "1D"}, "rubik long/short account ratio BTC 1D")
depth("/api/v5/rubik/stat/taker-volume", {"ccy": "BTC", "instType": "CONTRACTS", "period": "1D"}, "rubik taker volume BTC 1D")
depth("/api/v5/rubik/stat/contracts/open-interest-volume", {"ccy": "BTC", "period": "1H"}, "rubik OI+volume BTC 1H", maxpages=6)
depth("/api/v5/rubik/stat/contracts/long-short-account-ratio-contract", {"instId": "BTC-USDT-SWAP", "period": "1D"}, "rubik L/S ratio per contract BTC-USDT-SWAP 1D")
depth("/api/v5/rubik/stat/contracts/open-interest-history", {"instId": "BTC-USDT-SWAP", "period": "1D"}, "rubik OI history per contract 1D")
# funding history & liquidations: use before-style paging, one-page probes
r = P.get(O + "/api/v5/public/funding-rate-history", params={"instId": "BTC-USDT-SWAP", "limit": 100}); 
j = r.json() if r is not None and r.status_code == 200 else {}
d = j.get("data", [])
print("funding-rate-history newest page:", len(d), iso(d[0]["fundingTime"]) if d else None, iso(d[-1]["fundingTime"]) if d else None, j.get("msg") if j else (r.status_code if r is not None else None))
if d:
    end = d[-1]["fundingTime"]; n = len(d); pages = 1
    while pages < 40:
        r = P.get(O + "/api/v5/public/funding-rate-history", params={"instId": "BTC-USDT-SWAP", "limit": 100, "after": end}, gap=0.25)
        dd = r.json().get("data", []) if r is not None and r.status_code == 200 else []
        if not dd: break
        n += len(dd); pages += 1; end = dd[-1]["fundingTime"]
    print("funding history oldest:", iso(end), "rows", n, "pages", pages); out["funding_history_BTC_oldest"] = iso(end)
r = P.get(O + "/api/v5/public/liquidation-orders", params={"instType": "SWAP", "uly": "BTC-USDT", "state": "filled"})
j = r.json() if r is not None and r.status_code == 200 else {}
dd = j.get("data", [])
if dd:
    dets = dd[0].get("details", [])
    print("liquidation-orders: details", len(dets), iso(min(int(x["ts"]) for x in dets)) if dets else None, iso(max(int(x["ts"]) for x in dets)) if dets else None)
else:
    print("liquidation-orders:", None if r is None else r.status_code, j.get("msg") if j else None)
r = P.get(O + "/api/v5/market/history-candles", params={"instId": "BTC-USDT-SWAP", "bar": "1H", "limit": 100, "after": "1577836800000"})
d = r.json().get("data", []) if r is not None and r.status_code == 200 else []
print("history-candles 1H after 2020-01-01:", len(d), iso(d[0][0]) if d else None)
(P.OUT / "c_okx.json").write_text(json.dumps(out, indent=1))
