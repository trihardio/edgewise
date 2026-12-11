"""Round 13: fetch the public Kaggle set muamkh/ihsgstockdata (Yahoo-sourced IDX bars, CC BY-NC 4.0).

hourly  2020-04-16 .. 2023-01-06, minutes 2021-11-01 .. 2023-01-06, prices NOT adjusted for corporate actions.
No login: the public download endpoint redirects to a signed storage URL. Files land in data/cache/kaggle_ihsg/.
Usage: python scripts/research/idx_round13/fetch_kaggle.py hourly|minutes|daily [workers]
"""
from __future__ import annotations

import json
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "cache" / "kaggle_ihsg"
API = "https://www.kaggle.com/api/v1/datasets"
SET = "muamkh/ihsgstockdata"


def listing() -> list[tuple[str, int]]:
    cache = OUT / "files.json"
    if cache.exists():
        return [tuple(x) for x in json.loads(cache.read_text())]
    files, tok = [], None
    for _ in range(60):
        u = f"{API}/list/{SET}?pageSize=200" + (f"&pageToken={urllib.parse.quote(tok)}" if tok else "")
        d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "python-urllib"}), timeout=40))
        fs = d.get("datasetFiles") or []
        files += [(f["name"], f["totalBytes"]) for f in fs]
        tok = d.get("nextPageTokenNullable")
        if not tok or not fs:
            break
        time.sleep(0.3)
    cache.write_text(json.dumps(files))
    return files


def fetch(item: tuple[str, int]) -> str:
    name, size = item
    dst = OUT / name
    if dst.exists() and dst.stat().st_size == size:
        return "have"
    dst.parent.mkdir(parents=True, exist_ok=True)
    u = f"{API}/download/{SET}?fileName={urllib.parse.quote(name, safe='')}"
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "python-urllib"}), timeout=120) as r:
                body = r.read()
            if body[:2] == b"PK":  # large files come zipped
                import io
                import zipfile

                z = zipfile.ZipFile(io.BytesIO(body))
                body = z.read(z.namelist()[0])
            if body[:15].lstrip().startswith(b"<"):  # an HTML refusal sent as 200
                raise ValueError("html body")
            dst.write_bytes(body)
            return "ok"
        except Exception as e:  # noqa: BLE001
            err = repr(e)[:80]
            time.sleep(2 + 3 * attempt)
    return f"FAIL {name} {err}"


if __name__ == "__main__":
    folder = sys.argv[1]
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    OUT.mkdir(parents=True, exist_ok=True)
    items = [x for x in listing() if x[0].startswith(folder + "/") or (folder == "root" and "/" not in x[0])]
    t0 = time.time()
    with ThreadPoolExecutor(workers) as ex:
        res = list(ex.map(fetch, items))
    bad = [r for r in res if r.startswith("FAIL")]
    print(folder, "files", len(items), "ok", res.count("ok"), "have", res.count("have"), "fail", len(bad), f"{time.time() - t0:.0f}s")
    for b in bad[:15]:
        print(" ", b)
