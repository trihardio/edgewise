"""Hyperliquid info API with one shared speed limit (1,200 weight a minute per address)."""
import json, pathlib, time, urllib.request, urllib.error
D = pathlib.Path(__file__).parent / "data"
_last = [0.0]
def post(body, weight=20, budget=1000):
    gap = 60 * weight / budget
    for k in range(6):
        w = _last[0] + gap - time.time()
        if w > 0: time.sleep(w)
        _last[0] = time.time()
        try:
            r = urllib.request.Request("https://api.hyperliquid.xyz/info", data=json.dumps(body).encode(),
                                       headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(r, timeout=40) as f: return json.loads(f.read())
        except (urllib.error.URLError, TimeoutError, ConnectionError, json.JSONDecodeError) as e:
            err = e; time.sleep(5 * (k + 1))
    raise RuntimeError(f"{body} {err}")
