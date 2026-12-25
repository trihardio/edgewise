"""Members without a Bybit value: was the coin on Bybit then (closed since, or under another name)? Small slow requests to Bybit's public API."""
import json, re, time, urllib.request, urllib.parse
from pathlib import Path
import datetime as dt
D = Path(__file__).resolve().parent; get = lambda p: (time.sleep(.25), json.load(urllib.request.urlopen(urllib.request.Request("https://api.bybit.com/v5/market/" + p, headers={"User-Agent": "paper-research-reader"}), timeout=30)))[1]["result"]
inst = {}
for st in ("Trading", "Closed", "PreLaunch"):
    cur = ""
    while True:
        r = get(f"instruments-info?category=linear&status={st}&limit=1000" + (f"&cursor={urllib.parse.quote(cur)}" if cur else ""))
        for x in r.get("list", []):
            if x["contractType"] == "LinearPerpetual" and x["quoteCoin"] == "USDT": inst.setdefault(x["symbol"], []).append((st, x["baseCoin"], int(x["launchTime"]), int(x["deliveryTime"] or 0)))
        cur = r.get("nextPageCursor") or ""
        if not cur: break
d = lambda ms: dt.datetime.utcfromtimestamp(ms / 1000).strftime("%y-%m-%d") if ms else "-"
json.dump(inst, open(D / "data/bybit_inst_now.json", "w")); print("perps", len(inst), "closed", sum(v[0][0] == "Closed" for v in inst.values()))
bare = lambda s: re.sub(r"^1(?:0+|M)(?=[A-Z0-9])|(?<=[A-Z])10+$", "", s.replace("USDT", "")); by = {}
for s in inst: by.setdefault(bare(s), []).append(s)
names = "1000SHIB FET JUP 1000SATS TURBO NEIRO H W T M S LAYER BULLA 1MBABYDOGE USTC PLAY TST BEAMX AIOT TRADOOR BAS 4 SYRUP Q B TAKE RAYSOL F RVV C TAG G GUA O IDOL AGT MANTRA MDT D TRUST WET SKATE 1000000BOB BID BOB CROSS HOLO DODOX AZTEC DEEP YB TOWNS YALA".split()
for c in names:
    f = by.get(bare(c + "USDT"), []); out = []
    for s in f[:3]:
        r = get(f"account-ratio?category=linear&symbol={s}&period=1d&limit=2").get("list", []); out.append((s, [(a, d(l), d(e)) for a, _, l, e in inst[s]], d(int(r[0]["timestamp"])) if r else None))
    print(c, out, flush=True)
