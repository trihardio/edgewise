"""Polite cached HTTP for the listing-coverage study. Every response is cached to disk (sha1 of the URL), requests are
spaced, and HTTP 429/418/403 backs off and is never hammered. Binance fapi calls go through the app's shared budget
(edgewise.data.binance_budget) so the running app keeps its share. Plain urllib with a generic client name."""
from __future__ import annotations

import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "src"))
from edgewise.data import binance_budget  # noqa: E402

CACHE = ROOT / "data" / "results" / "research" / "round8" / "listing-coverage" / "http_cache"
CACHE.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "research-client/0.1"}
GAP = {"api.bybit.com": 0.25, "fapi.binance.com": 0.3, "api.binance.com": 0.3, "public.bybit.com": 0.3}
_last: dict[str, float] = {}


def get(url: str, tries: int = 5, cache: bool = True) -> bytes | None:
    """Body of `url` (cached), or None on 404 / 400. Raises after `tries` failures."""
    f = CACHE / (hashlib.sha1(url.encode()).hexdigest() + ".bin")
    if cache and f.exists():
        b = f.read_bytes()
        return None if b == b"__NONE__" else b
    host = url.split("/")[2]
    wait = 2.0
    for _ in range(tries):
        dt = GAP.get(host, 0.5) - (time.time() - _last.get(host, 0.0))
        if dt > 0:
            time.sleep(dt)
        _last[host] = time.time()
        req = urllib.request.Request(url, headers=UA)
        try:
            if host == "fapi.binance.com":
                with binance_budget.bulk():          # wait for room; never use the app's reserved share
                    r = binance_budget.urlopen(req, timeout=30)
            else:
                r = urllib.request.urlopen(req, timeout=30)
            with r:
                b = r.read()
            if cache:
                f.write_bytes(b)
            return b
        except urllib.error.HTTPError as e:
            if e.code in (404, 400):
                if cache:
                    f.write_bytes(b"__NONE__")
                return None
            if e.code in (418, 429, 403):
                ra = e.headers.get("Retry-After")
                wait = max(wait, float(ra) if ra and ra.isdigit() else wait)
                print(f"HTTP {e.code} on {host}: backing off {wait:.0f}s", flush=True)
            time.sleep(wait)
            wait = min(wait * 2, 120)
        except binance_budget.Busy:
            print("Binance budget full: waiting 60s", flush=True)
            time.sleep(60)
        except Exception as e:  # network hiccup
            print("net error", type(e).__name__, url[:80], flush=True)
            time.sleep(wait)
            wait = min(wait * 2, 120)
    raise RuntimeError(f"failed {url}")


def get_json(url: str, cache: bool = True):
    b = get(url, cache=cache)
    return None if b is None else json.loads(b)
