"""USDA FAS open data: weekly export sales by crop and marketing year, July 2025 on. The public DEMO_KEY allows few calls: when it says stop, wait."""
import json, time, urllib.request, urllib.error, net, pandas as pd
R = net.RAW / "esrapi"; R.mkdir(exist_ok=True); W = [(c, 2026) for c in (401, 801, 107, 101, 1404, 901, 902, 1505)] + [(c, 2027) for c in (401, 801, 107, 101, 1404, 901, 902, 1505)] + [(c, 2025) for c in (401, 801, 1404, 901, 902, 1505)]
for c, y in W:
    f = R / f"{c}_{y}.json"
    while not f.exists():
        try:
            with urllib.request.urlopen(urllib.request.Request(f"https://api.fas.usda.gov/api/esr/exports/commodityCode/{c}/allCountries/marketYear/{y}?api_key=DEMO_KEY", headers={"User-Agent": "paper-research-reader"}), timeout=120) as q: b = q.read(); left = q.headers.get("x-ratelimit-remaining")
            json.loads(b); t = f.with_suffix(".tmp"); t.write_bytes(b); t.rename(f); d = pd.DataFrame(json.loads(b)); print(c, y, len(d), d.weekEndingDate.min()[:10] if len(d) else "", d.weekEndingDate.max()[:10] if len(d) else "", "left", left, flush=True); time.sleep(5)
        except urllib.error.HTTPError as e: print(c, y, e.code, e.headers.get("retry-after"), flush=True); time.sleep(min(int(e.headers.get("retry-after") or 600), 3600) + 5 if e.code == 429 else 60)
        except Exception as e: print(c, y, repr(e)[:80], flush=True); time.sleep(30)
