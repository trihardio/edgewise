"""Shared helpers for the round 16 phase 2 data panel. Free public endpoints only, no keys.

At most 8 concurrent connections (one process-wide semaphore), back-off on HTTP 429 / 418 with Retry-After,
honest client name. A refusal is never retried with other headers.
"""
from __future__ import annotations

import http.client
import io
import re
import threading
import time
import urllib.parse
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
BV = ROOT / "data" / "cache" / "binance_vision"
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
CDN = "https://data.binance.vision"
UA = {"User-Agent": "research-client/0.1"}
COLS = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_volume", "trades",
        "tb_base", "tb_quote", "ignore"]
KEEP = ["open", "high", "low", "close", "volume", "quote_volume", "taker"]
LAST_MONTH = "2026-11"  # last full monthly file in the archive at build time (2026-12-22)
_sem = threading.BoundedSemaphore(8)
_pause_until = 0.0
_lock = threading.Lock()


_tl = threading.local()


def _conn(host: str) -> http.client.HTTPSConnection:
    """One persistent connection per thread and host (keep-alive saves the TLS handshake on 25,000 small files)."""
    cs = getattr(_tl, "c", None)
    if cs is None:
        cs = _tl.c = {}
    if host not in cs:
        cs[host] = http.client.HTTPSConnection(host, timeout=60)
    return cs[host]


def get(url: str, tries: int = 6) -> bytes | None:
    """Bytes, or None on 404/400. Honours Retry-After on 429/418. Raises on 403 (a refusal is never retried with
    other headers) and after `tries` other failures."""
    global _pause_until
    url = urllib.parse.quote(url, safe=":/?&=%._-~+,")  # non-ASCII symbol folders exist in the archive
    u = urllib.parse.urlsplit(url)
    target = u.path + (f"?{u.query}" if u.query else "")
    for k in range(tries):
        wait = _pause_until - time.time()
        if wait > 0:
            time.sleep(wait)
        try:
            with _sem:
                conn = _conn(u.netloc)
                conn.request("GET", target, headers=UA)
                r = conn.getresponse()
                body = r.read()
                status, ra = r.status, r.getheader("Retry-After")
        except (http.client.HTTPException, TimeoutError, ConnectionError, OSError):
            _tl.c.pop(u.netloc, None)
            time.sleep(2.0 * (k + 1))
            continue
        if status == 200:
            return body
        if status in (404, 400):
            return None
        if status in (429, 418):
            sec = float(ra) if ra and ra.replace(".", "", 1).isdigit() else 30.0 * (k + 1)
            with _lock:
                _pause_until = max(_pause_until, time.time() + sec)
            continue
        if status == 403:
            raise RuntimeError(f"refused (403): {url}")
        time.sleep(2.0 * (k + 1))
    raise RuntimeError(f"failed after {tries} tries: {url}")


def list_keys(prefix: str, delimiter: bool = False) -> list[tuple[str, int]]:
    """[(key or common prefix, size)] under `prefix` in the bucket, following pagination."""
    out: list[tuple[str, int]] = []
    marker = ""
    while True:
        q = f"{S3}?prefix={prefix}" + ("&delimiter=/" if delimiter else "") + (f"&marker={marker}" if marker else "")
        xml = (get(q) or b"").decode("utf-8")
        if delimiter:
            got = [(p, 0) for p in re.findall(r"<Prefix>([^<]+)</Prefix>", xml)[1:]]
        else:
            got = [(m.group(1), int(m.group(2))) for m in re.finditer(r"<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>", xml, re.S)]
        out += got
        if "<IsTruncated>true</IsTruncated>" not in xml:
            return out
        nxt = re.search(r"<NextMarker>([^<]+)</NextMarker>", xml)
        marker = nxt.group(1) if nxt else got[-1][0]


def parse_zip(raw: bytes) -> pd.DataFrame:
    """Binance kline zip -> frame with KEEP columns, UTC index named time. Microsecond stamps (2025+) handled."""
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        txt = z.read(z.namelist()[0]).decode("utf-8")
    rows = [ln.split(",")[:12] for ln in txt.splitlines() if ln and ln[0].isdigit()]
    if not rows:
        return pd.DataFrame(columns=KEEP)
    df = pd.DataFrame(rows, columns=COLS).apply(pd.to_numeric, errors="coerce")
    t = df["open_time"].astype("int64")
    df.index = pd.to_datetime(np.where(t > 10**14, t // 1000, t), unit="ms", utc=True)
    df.index.name = "time"
    df["taker"] = (df["tb_quote"] / df["quote_volume"].where(df["quote_volume"] > 0)).clip(0, 1)
    return df[KEEP]


def checksum_ok(raw: bytes, sidecar: bytes | None) -> bool | None:
    """True/False against the .CHECKSUM sidecar (sha256 hex + filename); None when the sidecar is not served."""
    if not sidecar:
        return None
    import hashlib
    m = re.match(rb"\s*([0-9a-fA-F]{64})", sidecar)
    if not m:
        return None
    return hashlib.sha256(raw).hexdigest() == m.group(1).decode().lower()


def atomic_parquet(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    df.to_parquet(tmp)
    tmp.replace(path)
