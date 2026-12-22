"""One polite GET to www.idx.id: generic named client, 1 request a second, no login, no forged headers."""
import json, time, urllib.request
B = "https://www.idx.id"
def raw(path, pause=1.0, timeout=60):
    time.sleep(pause)
    with urllib.request.urlopen(urllib.request.Request(B + path, headers={"User-Agent": "research-client/1.0"}), timeout=timeout) as r:
        return r.read()
def js(path, **k):
    return json.loads(raw(path, **k))
