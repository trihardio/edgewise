"""Second Polymarket sample with NO volume filter. Total volume is only known afterwards, and a long shot that comes in trades far more than one that dies,
so a volume floor quietly keeps the winners. Every fourth pair of days, every market that was listed 7+ days before its scheduled end, sport and up/down left out."""
import sys, json, time, hashlib, urllib.parse, datetime as T, concurrent.futures as cf, pathlib
from dl_pm import g, KEEP
D = pathlib.Path(__file__).parent / "data"; OFF = int(sys.argv[1]) if len(sys.argv) > 1 else 0; SRC = "pm_all" + (str(OFF) if OFF else ""); O = D / SRC; O.mkdir(exist_ok=True)
def window(a):
    f = O / f"m_{a:%Y%m%d}.jsonl"
    if f.exists(): return f"{f.name} have"
    rows, cur, n = [], None, 0; q = {"closed": "true", "limit": 100, "end_date_min": f"{a:%Y-%m-%dT00:00:00Z}", "end_date_max": f"{a + T.timedelta(days=1):%Y-%m-%dT23:59:59Z}", "start_date_max": f"{a - T.timedelta(days=7):%Y-%m-%dT00:00:00Z}"}
    while True:
        x = g("https://gamma-api.polymarket.com/markets/keyset?" + urllib.parse.urlencode({**q, **({"after_cursor": cur} if cur else {})})); ms = x.get("markets", [])
        for m in ms:
            n += 1
            if "updown-" in m["slug"] or "up-or-down" in m["slug"] or m.get("gameStartTime"): continue
            e = (m.get("events") or [{}])[0]; rows.append({**{k: m.get(k) for k in KEEP}, "ev": e.get("id"), "evt": e.get("title"), "series": e.get("seriesSlug"), "tags": []})
        cur = x.get("next_cursor")
        if not cur or not ms: break
    f.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8"); return f"{f.name} seen {n} kept {len(rows)}"
def hist(t):
    try: h = g(f"https://data-api.polymarket.com/v2/prices-history?token_id={t[1]}&interval=max&bucket_seconds=10800")["data"]
    except RuntimeError: return None
    return json.dumps({"id": t[0], "h": [[x["timestamp"], round(x["price"], 4)] for x in h if x["resolution_seconds"]]})
if __name__ == "__main__":
    w = []; a = T.datetime(2024, 1, 3) + T.timedelta(days=OFF)
    while a < T.datetime(2026, 12, 19): w.append(a); a += T.timedelta(days=8)
    with cf.ThreadPoolExecutor(6) as ex:
        for s in ex.map(window, w): print(s, flush=True)
    todo = []
    for f in sorted(O.glob("m_*.jsonl")):
        ms = [json.loads(l) for l in open(f) if l.strip()]; ms = [m for m in ms if m.get("clobTokenIds") and len(json.loads(m["clobTokenIds"])) == 2 and (m["volumeNum"] or 0) > 0]
        ms.sort(key=lambda m: hashlib.md5(str(m["ev"]).encode()).hexdigest()); todo += [(m["id"], json.loads(m["clobTokenIds"])[0]) for m in ms[:350]]
    out = D / f"{SRC}_px.jsonl"; done = {json.loads(l)["id"] for l in open(out)} if out.exists() else set(); todo = [t for t in todo if t[0] not in done]; print(len(todo), "to price", flush=True)
    with open(out, "a") as f, cf.ThreadPoolExecutor(10) as ex:
        for i, r in enumerate(ex.map(hist, todo)):
            if r: f.write(r + "\n")
            if i % 2000 == 0: f.flush(); print(i, flush=True)
    print("done", flush=True)
