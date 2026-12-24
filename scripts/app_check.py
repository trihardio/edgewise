"""Does the running app still work? Catches again what went wrong in December 2026 (D-245).

    make app-check       the app on :8000, two to four minutes; it only reads

The paper pages answer in time, no paper account stopped on an error, Bitcoin's change agrees with a second source, and every
screen opens at two window sizes without an error. The screens need `playwright-cli`; without it that part is skipped and said.
Exit code 1 when something is wrong.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
BASE = "http://127.0.0.1:8000"
# seconds a page may wait for its data; the Practice account once took 89.8
LIMITS = {"/api/meta": 5, "/api/bots/live": 5, "/api/paper-books": 10, "/api/paper": 15, "/api/paper/hand": 15,
          "/api/forward/brief?period=day": 15, "/api/forward/brief?period=week": 15, "/api/forward-bot": 15, "/api/events": 15}
SIZES = ((1440, 900), (1000, 640))
APART = 1.5  # points between Bitcoin's change on Quant and at Binance: they are read at different minutes, a lost day shows more


def ask(path: str, wait: float = 90) -> tuple[Any, float]:
    began = time.monotonic()
    with urllib.request.urlopen(BASE + path, timeout=wait) as r:
        return json.load(r), time.monotonic() - began


def slow(limits: dict[str, float]) -> list[str]:
    out = []
    for path, limit in limits.items():
        try:
            took = ask(path)[1]
        except (OSError, ValueError) as e:
            out.append(f"{path}: {e}")
            continue
        if took > limit:
            out.append(f"{path} took {took:.1f} s, the limit is {limit} s")
    return out


def stopped(books: list[dict[str, Any]]) -> list[str]:
    """An account that waits for its data has no `error`; one with an `error` does not trade until somebody mends it."""
    return [f"paper account {b['name']}: {str(b['error'])[:160]}" for b in books if b["error"]]


def bitcoin(quant: float | None, binance: float | None) -> list[str]:
    if quant is None or binance is None:
        return ["Bitcoin's change is missing on Quant or at Binance"]
    return [f"Bitcoin's change is {quant:+.1f}% on Quant and {binance:+.1f}% at Binance"] if abs(quant - binance) > APART else []


def screens(size: tuple[int, int]) -> list[str]:
    w, h = size
    pw = ["playwright-cli", f"-s=check{w}"]
    try:
        subprocess.run([*pw, "open", BASE], capture_output=True, check=True, timeout=60)
        subprocess.run([*pw, "resize", str(w), str(h)], capture_output=True, check=True, timeout=30)
        got = subprocess.run([*pw, "run-code", "--filename=ui/tests/look/every-screen.js"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=900, check=False).stdout
    finally:
        subprocess.run([*pw, "close"], capture_output=True, check=False)
    line = next((x for x in got.splitlines() if x.startswith('"{')), None)
    if line is None:
        return [f"{w}x{h}: the look at the screens broke off: {got.strip()[:200]}"]
    d = json.loads(json.loads(line))
    print(f"{w}x{h}: {d['seen']} screens and tabs opened")
    return [f"{w}x{h} {x}" for x in d["wrong"]] + ([] if d["seen"] > 40 else [f"{w}x{h}: only {d['seen']} screens and tabs opened"])


def main() -> int:
    try:
        ask("/api/meta", 10)
    except (OSError, urllib.error.URLError) as e:
        print(f"FIX  the app does not answer on {BASE}: {e}")
        return 1
    wrong = slow(LIMITS) + stopped(ask("/api/paper-books")[0]["books"])
    quant = next((r for r in ask("/api/quant/returns")[0]["rows"] if r["key"] == "BTC"), {})
    quote = ask("/api/quotes?symbols=BINANCE:BTCUSDT")[0]["quotes"][0]
    wrong += bitcoin(quant.get("returns", {}).get("1D"), quote.get("change_pct"))
    if shutil.which("playwright-cli"):
        with ThreadPoolExecutor(len(SIZES)) as pool:
            wrong += [x for part in pool.map(screens, SIZES) for x in part]
    else:
        print("The screens were not opened: playwright-cli is not installed.")
    print("\n".join(f"FIX  {x}" for x in wrong) or "The app works: pages, accounts, figures and screens.")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
