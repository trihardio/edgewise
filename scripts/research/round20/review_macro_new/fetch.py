"""Export sales the lab did not have: marketing year 2026/27 (weeks after the 2025/26 year) and 2024/25 (July-August 2025).
Public DEMO_KEY; stops at the first 'too many requests' answer and never retries round it."""
import json, time, urllib.request, urllib.error
from pathlib import Path
R = Path(__file__).parent / "data/api"; R.mkdir(parents=True, exist_ok=True)
W = [(401, 2027), (801, 2027), (107, 2027), (1404, 2027), (101, 2027), (901, 2027), (902, 2027), (1505, 2027),
     (401, 2025), (801, 2025), (1404, 2025), (901, 2025), (902, 2025), (1505, 2025)]
for c, y in W:
    f = R / f"{c}_{y}.json"
    if f.exists(): continue
    u = f"https://api.fas.usda.gov/api/esr/exports/commodityCode/{c}/allCountries/marketYear/{y}?api_key=DEMO_KEY"
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-research-reader"}), timeout=120) as q:
            b = q.read(); left = q.headers.get("x-ratelimit-remaining")
        d = json.loads(b); t = f.with_suffix(".tmp"); t.write_bytes(b); t.rename(f); w = [x["weekEndingDate"][:10] for x in d]
        print(c, y, len(d), min(w, default=""), max(w, default=""), "left", left, flush=True); time.sleep(6)
    except urllib.error.HTTPError as e: print(c, y, e.code, "retry-after", e.headers.get("retry-after")); break
    except Exception as e: print(c, y, repr(e)[:100]); break
