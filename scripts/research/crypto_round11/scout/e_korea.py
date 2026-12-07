"""Scout 2e: Upbit and Bithumb public candles / market lists / notice endpoints. Default client identity; a refusal is recorded, not retried differently."""
import json, re
from datetime import datetime, timezone
import probe_lib as P
out = {}
def j(url, params=None, gap=0.3):
    r = P.get(url, params=params, gap=gap)
    st = None if r is None else r.status_code
    try:
        return st, r.json(), r
    except Exception:
        return st, None, r
# Upbit
st, d, _ = j("https://api.upbit.com/v1/market/all", {"isDetails": "true"}); krw = [m for m in d if m["market"].startswith("KRW-")] if d else []
print("upbit market/all", st, len(d or []), "KRW markets", len(krw), "fields", sorted(d[0].keys()) if d else None, flush=True)
out["upbit_market_all"] = {"status": st, "n": len(d or []), "krw": len(krw)}
for iv in ("months", "weeks", "days", "minutes/60"):
    st, c, _ = j(f"https://api.upbit.com/v1/candles/{iv}", {"market": "KRW-BTC", "count": 200, "to": "2026-12-08T00:00:00Z"})
    print("upbit candles", iv, st, len(c or []), (c[-1]["candle_date_time_utc"] if c else None), flush=True)
# paging depth for KRW-BTC daily: go back by `to`
to, n, pages, oldest = "2026-12-08T00:00:00Z", 0, 0, None
while pages < 20:
    st, c, _ = j("https://api.upbit.com/v1/candles/days", {"market": "KRW-BTC", "count": 200, "to": to}, gap=0.2)
    if not c: break
    n += len(c); pages += 1; oldest = c[-1]["candle_date_time_utc"]; to = oldest + "Z"
    if len(c) < 200: break
print("upbit KRW-BTC daily candles back to", oldest, "rows", n, "pages", pages); out["upbit_krw_btc_daily"] = {"oldest": oldest, "rows": n}
st, c, _ = j("https://api.upbit.com/v1/candles/minutes/60", {"market": "KRW-BTC", "count": 200, "to": "2020-01-01T00:00:00Z"}); print("upbit 60m candles to=2020-01-01:", st, len(c or []), c[-1]["candle_date_time_utc"] if c else None)
# first candle of a few KRW markets (listing date) via months: 1 request each
firsts = {}
for m in ["KRW-ENS", "KRW-SUI", "KRW-ONDO", "KRW-WIF", "KRW-PEPE", "KRW-ENA"]:
    st, c, _ = j("https://api.upbit.com/v1/candles/months", {"market": m, "count": 200, "to": "2026-12-08T00:00:00Z"})
    firsts[m] = (c[-1]["candle_date_time_utc"][:10] if c else st)
print("upbit first monthly candle:", firsts, flush=True)
# notices
st, d, r = j("https://api-manager.upbit.com/api/v1/announcements", {"os": "web", "page": 1, "per_page": 20, "category": "trade"})
print("upbit announcements", st, (list(d["data"].keys()) if d and "data" in d else None), "total", d["data"].get("total_count") if d and "data" in d else None, flush=True)
out["upbit_announcements"] = {"status": st}
# Bithumb
st, d, _ = j("https://api.bithumb.com/v1/market/all", {"isDetails": "true"}); print("bithumb market/all", st, len(d or []), (d[0] if d else None), flush=True)
out["bithumb_market_all"] = {"status": st, "n": len(d or [])}
for iv in ("days", "weeks", "months", "minutes/60"):
    st, c, _ = j(f"https://api.bithumb.com/v1/candles/{iv}", {"market": "KRW-BTC", "count": 200, "to": "2026-12-08 00:00:00"})
    print("bithumb candles", iv, st, len(c or []), (c[-1].get("candle_date_time_utc") if c else None), flush=True)
to, n, pages, oldest = "2026-12-08 00:00:00", 0, 0, None
while pages < 20:
    st, c, _ = j("https://api.bithumb.com/v1/candles/days", {"market": "KRW-BTC", "count": 200, "to": to}, gap=0.2)
    if not c or not isinstance(c, list): break
    n += len(c); pages += 1; oldest = c[-1]["candle_date_time_utc"]; to = oldest.replace("T", " ")
    if len(c) < 200: break
print("bithumb KRW-BTC daily back to", oldest, "rows", n, "pages", pages); out["bithumb_krw_btc_daily"] = {"oldest": oldest, "rows": n}
for u in ["https://feed.bithumb.com/notice", "https://api.bithumb.com/v1/notice", "https://cafe.bithumb.com/view/boards/43"]:
    r = P.get(u, gap=0.5)
    print("bithumb notice try", u, None if r is None else r.status_code, None if r is None else (r.headers.get("content-type", "")[:40], len(r.content), re.sub(r"\s+", " ", r.text[:120])), flush=True)
(P.OUT / "e_korea.json").write_text(json.dumps(out, indent=1))
