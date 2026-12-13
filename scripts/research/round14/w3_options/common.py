"""Round 14 W3 (crypto options premium): shared helpers. HTTP with payload checks, Black-76, paths.

All prices in USD unless a name says otherwise. Deribit BTC/ETH options are inverse (premium in coin); this study books
every trade in USD as a USD-margined trader would: premium converted at the index at entry, settlement paid at the
delivery price. Time: UTC everywhere.
"""

from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
CACHE = HERE / "cache"
OUT = HERE / "out"
CACHE.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)
UA = {"User-Agent": "edgewise-research"}
DERIBIT = "https://www.deribit.com/api/v2/public/"
HISTORY = "https://history.deribit.com/api/v2/public/"


def get_json(base: str, method: str, params: dict, sleep: float = 0.35, tries: int = 4) -> dict:
    """GET a Deribit public method. Refuses (raises) on an error payload, which can come back as HTTP 200."""
    url = f"{base}{method}?{urllib.parse.urlencode(params)}"
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                obj = json.loads(r.read())
            time.sleep(sleep)
            if "error" in obj or "result" not in obj:
                raise RuntimeError(f"Deribit error payload: {str(obj)[:200]}")
            return obj["result"]
        except Exception:  # noqa: BLE001 - retry politely, then raise
            if k == tries - 1:
                raise
            time.sleep(2.0 * (k + 1))
    raise RuntimeError("unreachable")


# Black-76 on the forward, r = 0 (Deribit's own convention for USD option value = coin price x forward) ----------------
def b76(f, k, t, s, call):
    f, k, t, s = (np.asarray(x, dtype=float) for x in (f, k, t, s))
    st = s * np.sqrt(np.maximum(t, 1e-12))
    d1 = (np.log(f / k) + 0.5 * st**2) / st
    d2 = d1 - st
    c = f * norm.cdf(d1) - k * norm.cdf(d2)
    p = k * norm.cdf(-d2) - f * norm.cdf(-d1)
    return np.where(call, c, p)


def delta(f, k, t, s, call):
    st = np.asarray(s, float) * np.sqrt(np.maximum(np.asarray(t, float), 1e-12))
    d1 = (np.log(np.asarray(f, float) / np.asarray(k, float)) + 0.5 * st**2) / st
    return np.where(call, norm.cdf(d1), norm.cdf(d1) - 1.0)


def strike_for_delta(f: float, t: float, s: float, absdelta: float, call: bool) -> float:
    """Strike whose Black-76 delta (on the forward) is +absdelta (call) or -absdelta (put) at vol s."""
    st = s * np.sqrt(t)
    d1 = norm.ppf(absdelta) if call else -norm.ppf(absdelta)
    return float(f * np.exp(-d1 * st + 0.5 * st**2))


def grid_step(coin: str, spot: float) -> float:
    """Strike spacing used to round model strikes. Measured from the Tardis snapshots (see report)."""
    if coin == "BTC":
        return 250.0 if spot < 10_000 else 500.0 if spot < 30_000 else 1000.0
    return 5.0 if spot < 300 else 10.0 if spot < 800 else 25.0 if spot < 2_000 else 50.0


if __name__ == "__main__":  # self-check: put-call parity and delta round trip
    f, t, s = 50_000.0, 7 / 365, 0.6
    k = strike_for_delta(f, t, s, 0.2, call=False)
    assert abs(float(delta(f, k, t, s, False)) + 0.2) < 1e-9
    c, p = b76(f, k, t, s, True), b76(f, k, t, s, False)
    assert abs(float(c - p) - (f - k)) < 1e-6
    print("ok", round(k, 1), round(float(p), 2))
