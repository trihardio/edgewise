"""Scout helpers: polite GET with the default python-requests identity, an evidence log, and S3 listing for data.binance.vision.

No custom User-Agent, no cookies. Every request is appended to data/results/research/crypto_round11/scout/requests.jsonl.
A 403 / 429 / captcha is recorded and returned as is: callers must not retry with another identity.
"""
import json
import re
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "data" / "results" / "research" / "crypto_round11" / "scout"
PROBE = ROOT / "data" / "cache" / "round11_probe"
LOG = OUT / "requests.jsonl"
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
_last = [0.0]


def get(url: str, params: dict | None = None, gap: float = 0.25, timeout: int = 30, method: str = "GET", json_body=None):
    """One request, at most 4 a second. Returns the requests.Response, or None on a network error."""
    dt = time.time() - _last[0]
    if dt < gap:
        time.sleep(gap - dt)
    _last[0] = time.time()
    try:
        r = requests.request(method, url, params=params, timeout=timeout, json=json_body)
        rec = {"url": r.url[:300], "method": method, "status": r.status_code, "bytes": len(r.content),
               "ctype": r.headers.get("content-type", "")[:60]}
    except Exception as e:  # network error: log and return None
        r = None
        rec = {"url": url[:300], "method": method, "status": "ERR", "err": str(e)[:150]}
    with open(LOG, "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    return r


def s3_list(prefix: str, delimiter: bool = False, max_pages: int = 50):
    """(keys[(key, size, lastmodified)], common_prefixes) under prefix in the data.binance.vision bucket."""
    keys, prefixes, marker = [], [], ""
    for _ in range(max_pages):
        p = {"prefix": prefix, "max-keys": 1000}
        if delimiter:
            p["delimiter"] = "/"
        if marker:
            p["marker"] = marker
        r = get(S3, params=p)
        if r is None or r.status_code != 200:
            return keys, prefixes, (None if r is None else r.status_code)
        x = r.text
        for m in re.finditer(r"<Contents><Key>(.*?)</Key><LastModified>(.*?)</LastModified>.*?<Size>(\d+)</Size>", x, re.S):
            keys.append((m.group(1), int(m.group(3)), m.group(2)))
        prefixes += re.findall(r"<CommonPrefixes><Prefix>(.*?)</Prefix>", x)
        if "<IsTruncated>true</IsTruncated>" not in x:
            break
        nm = re.findall(r"<NextMarker>(.*?)</NextMarker>", x)
        marker = nm[0] if nm else (keys[-1][0] if keys else "")
    return keys, prefixes, 200
