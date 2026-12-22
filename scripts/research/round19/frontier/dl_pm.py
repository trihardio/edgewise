"""Polymarket: every closed two-way market with at least $20,000 traded, by scheduled end month. Up/Down five-minute coin flips left out."""
import json, sys, time, urllib.request, urllib.parse, datetime as D, concurrent.futures as cf, pathlib, collections
OUT = pathlib.Path(__file__).parent / "data" / "pm"; OUT.mkdir(parents=True, exist_ok=True)
KEEP = ["id","question","conditionId","slug","endDate","startDate","closedTime","outcomes","outcomePrices","volumeNum","clobTokenIds","feeType","negRisk","gameStartTime","liquidityNum","sportsMarketType","acceptingOrdersTimestamp"]
def g(u):
    for k in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r: return json.loads(r.read())
        except Exception as e: err = e; time.sleep(2 * (k + 1))
    raise RuntimeError(f"{u} {err}")
def window(a, b):
    f = OUT / f"m_{a:%Y%m%d}.jsonl"
    if f.exists(): return f"{f.name} have"
    rows, cur, n = [], None, 0
    q = {"closed": "true", "volume_num_min": 20000, "limit": 100, "end_date_min": f"{a:%Y-%m-%dT%H:%M:%SZ}", "end_date_max": f"{b - D.timedelta(seconds=1):%Y-%m-%dT%H:%M:%SZ}"}
    while True:
        x = g("https://gamma-api.polymarket.com/markets/keyset?" + urllib.parse.urlencode({**q, **({"after_cursor": cur} if cur else {})}))
        ms = x.get("markets", [])
        for m in ms:
            n += 1
            if "updown-" in m["slug"] or "up-or-down" in m["slug"]: continue
            e = (m.get("events") or [{}])[0]
            rows.append({**{k: m.get(k) for k in KEEP}, "ev": e.get("id"), "evt": e.get("title"), "series": e.get("seriesSlug"), "tags": [t.get("slug") for t in (e.get("tags") or m.get("tags") or [])]})
        cur = x.get("next_cursor")
        if not cur or not ms: break
    f.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    return f"{f.name} seen {n} kept {len(rows)}"
if __name__ == "__main__":
    a, w = D.datetime(2023, 1, 1), []
    while a < D.datetime(2026, 12, 21):
        step = 31 if a.year < 2024 else 7 if a < D.datetime(2025, 9, 1) else 2
        w.append((a, a + D.timedelta(days=step))); a = w[-1][1]
    if len(sys.argv) > 1: w = w[-int(sys.argv[1]):]
    with cf.ThreadPoolExecutor(6) as ex:
        for s in ex.map(lambda t: window(*t), w): print(s, flush=True)
