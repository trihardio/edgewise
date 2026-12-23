"""Shared downloader for the labs: one file at a time across all labs, at most RATE bytes a second.

The Mac's Wi-Fi is weak (-82 dBm, link down to 6 Mbps). On 2026-12-23 the connection kept dropping and 12 labs died; big downloads make it worse.
    sys.path.insert(0, "scripts/research/round20"); from net import get
    raw = get("https://...")                       # bytes
    get("https://...", "scripts/research/round20/<lab>/data/x.zip")   # to a file; an existing file is not fetched again
"""
from __future__ import annotations

import fcntl
import os
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

RATE = 2_000_000
LOCK = Path(tempfile.gettempdir()) / "round20-net.lock"
AGENT = {"User-Agent": "paper-research-reader"}


def get(url: str, to: str | Path | None = None, headers: dict | None = None, timeout: float = 60, tries: int = 5) -> bytes | Path:
    if to is not None and Path(to).exists():
        return Path(to)
    for n in range(tries):
        try:
            raw = _once(url, headers or {}, timeout)
            break
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or n == tries - 1:
                raise
        except OSError:
            if n == tries - 1:
                raise
        time.sleep(5 * 2**n)  # outside the lock, so the others go on
    if to is None:
        return raw
    to = Path(to)
    to.parent.mkdir(parents=True, exist_ok=True)
    part = to.with_name(f"{to.name}.{os.getpid()}.part")
    part.write_bytes(raw)
    part.replace(to)  # a file that exists is whole
    return to


def _once(url: str, headers: dict, timeout: float) -> bytes:
    with LOCK.open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        start, parts, size = time.monotonic(), [], 0
        with urllib.request.urlopen(urllib.request.Request(url, headers={**AGENT, **headers}), timeout=timeout) as r:
            want = r.headers.get("Content-Length")
            while chunk := r.read(65536):
                parts.append(chunk)
                size += len(chunk)
                time.sleep(max(0.0, size / RATE - (time.monotonic() - start)))
        if want and size != int(want):
            raise OSError(f"{url}: got {size} of {want} bytes")
        return b"".join(parts)


if __name__ == "__main__":  # self-check: a local server, two readers at once, the speed cap and the one-at-a-time lock
    import http.server
    import threading

    body = os.urandom(1_500_000)

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass

    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    t0, got = time.monotonic(), []
    ts = [threading.Thread(target=lambda: got.append(get(f"http://127.0.0.1:{s.server_port}/"))) for _ in range(2)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    took = time.monotonic() - t0
    assert got == [body, body] and took > 1.8, took
    print(f"ok: 2 x 1.5 MB in {took:.1f} s")
