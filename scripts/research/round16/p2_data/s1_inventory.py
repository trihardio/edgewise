"""Task 1: list the data.binance.vision futures/um monthly archive (klines 1h, 15m, 5m, 1m; fundingRate).
Writes inventory.json {sym: {"1h": [[month, size], ...], ..., "fund": [...]}} (resumable: skips symbols already listed).

  .venv/bin/python -I scripts/research/round16/p2_data/s1_inventory.py
"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import common as c  # noqa: E402

OUT = c.HERE / "inventory.json"
IVS = ["1h", "15m", "5m", "1m"]


def months(prefix: str, sym: str, iv: str) -> list[list]:
    res = []
    for k, size in c.list_keys(prefix):
        if k.endswith(".zip"):
            res.append([k.rsplit("-", 2)[-2] + "-" + k.rsplit("-", 1)[-1][:2], size])
    return res


def one(sym: str) -> tuple[str, dict]:
    d = {}
    for iv in IVS:
        d[iv] = months(f"data/futures/um/monthly/klines/{sym}/{iv}/", sym, iv)
    d["fund"] = []
    for k, size in c.list_keys(f"data/futures/um/monthly/fundingRate/{sym}/"):
        if k.endswith(".zip"):
            d["fund"].append([k.rsplit("-", 2)[-2] + "-" + k.rsplit("-", 1)[-1][:2], size])
    return sym, d


def main() -> None:
    syms = sorted(p.rstrip("/").rsplit("/", 1)[-1] for p, _ in c.list_keys("data/futures/um/monthly/klines/", True))
    print(len(syms), "kline symbol folders", flush=True)
    inv = json.loads(OUT.read_text()) if OUT.exists() else {}
    todo = [s for s in syms if s not in inv]
    with ThreadPoolExecutor(8) as ex:
        for k, (s, d) in enumerate(ex.map(one, todo), 1):
            inv[s] = d
            if k % 100 == 0:
                OUT.write_text(json.dumps(inv))
                print(k, flush=True)
    OUT.write_text(json.dumps(inv))
    print("done", len(inv), flush=True)


if __name__ == "__main__":
    main()
