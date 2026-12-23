"""One polite GET: waits as long as the site asks, retries a dropped line."""
import gzip, time, urllib.error, urllib.request


def get(u, tries=20, pause=1.0, timeout=60):
    for k in range(tries):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-research-reader", "Accept-Encoding": "gzip"}), timeout=timeout).read(); b = gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b; time.sleep(pause); return b
        except urllib.error.HTTPError as e:
            if e.code in (400, 404): return None
            w = float(e.headers.get("Retry-After") or 30); print("wait", e.code, w, u[:90], flush=True); time.sleep(min(w + 2, 600))
        except Exception as e:  # noqa: BLE001  dropped line or no name server
            print("again", repr(e)[:90], flush=True); time.sleep(5 * (k + 1))
    raise RuntimeError("gave up " + u[:120])
