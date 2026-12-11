"""Crypto round 12: read the paper ledger (data/portfolio/paper.json, READ-ONLY) into one flat table per closed trade and
per unfilled order, with the setup fields the scan recorded. Shared by forensics.py, reconcile.py and ict.py.

Nothing here writes to data/portfolio. The copy read is the file as it stands when the script runs; the run date and
the counts are written next to every result so a later re-run can be compared.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
PAPER = ROOT / "data" / "portfolio" / "paper.json"
OUT = ROOT / "data" / "results" / "research" / "crypto_round12"
OUT.mkdir(parents=True, exist_ok=True)
FLAGS = ("trend", "structure", "volume", "level", "relative_strength", "volatility")
_ATR = re.compile(r"ATR ([0-9.]+)%")
_STOP = re.compile(r"stop ([0-9.]+)% away")
_LIQ = re.compile(r"(thin|modest|good|deep|high|low) liquidity")


def _row(x: dict, closed: bool) -> dict:
    s = x.get("setup") or {}
    bot = s.get("bot") or {}
    mk = bot.get("market") or {}
    fl = s.get("flags") or {}
    why = " ".join(s.get("why") or [])
    a, st, lq = _ATR.search(why), _STOP.search(why), _LIQ.search(why)
    r = {
        "id": x["id"], "symbol": x["symbol"], "venue": x["symbol"].split(":")[0], "side": x["side"],
        "type": x.get("type"), "strategy": s.get("strategy"), "spec": s.get("spec"), "kind": s.get("kind"),
        "tf": s.get("tf"), "grade": s.get("grade"), "risk_label": s.get("risk"), "rr": s.get("rr"),
        "met": s.get("met"), "total": s.get("total"), "fired": s.get("fired"), "level": s.get("level"),
        "size_pct": s.get("size_pct"), "cost_r": s.get("cost_r"), "by_bot": bool(bot),
        "confidence": bot.get("confidence"), "confluence": bot.get("confluence"), "bot_size": bot.get("size"),
        "risk_pct": bot.get("risk_pct"), "btc_read": mk.get("btc"), "alts_read": mk.get("alts"),
        "atr_pct": float(a.group(1)) if a else np.nan, "stop_pct": float(st.group(1)) if st else np.nan,
        "liquidity": lq.group(1) if lq else None, "leverage": x.get("leverage"),
    }
    for f in FLAGS:
        r["f_" + f] = fl.get(f) if fl else None
    if closed:
        init = x.get("init") or {}
        r.update({"entry": x["entry"], "stop": x["stop"], "target": x["target"], "init_stop": init.get("stop", x["stop"]),
                  "init_target": init.get("target", x["target"]), "placed": init.get("placed"), "opened": x["opened"],
                  "closed": x["closed"], "reason": x["reason"], "r": x["r"], "pnl": x["pnl"], "exit": x["exit"],
                  "funding": x.get("funding"), "fees": (x.get("entry_fee") or 0) + (x.get("exit_fee") or 0),
                  "risk_cash": x.get("risk"), "high": x.get("high"), "low": x.get("low"),
                  "partials": json.dumps(x.get("exits")) if x.get("exits") else None})
    else:
        r.update({"price": x.get("price"), "stop": x.get("stop"), "target": x.get("target"), "created": x.get("created"),
                  "ended": x.get("ended"), "end_reason": x.get("reason"), "expires": x.get("expires")})
    return r


def load() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    d = json.loads(PAPER.read_text())
    tr = pd.DataFrame([_row(x, True) for x in d["trades"] if x.get("market") == "crypto"])
    un = pd.DataFrame([_row(x, False) for x in d["unfilled"] if x.get("market") == "crypto"])
    for c in ("opened", "closed", "placed"):
        tr[c + "_dt"] = pd.to_datetime(tr[c], unit="s", utc=True)
    meta = {"read_utc": pd.Timestamp.now(tz="UTC").isoformat(), "trades": len(tr), "unfilled": len(un),
            "orders_open": sum(o.get("market") == "crypto" for o in d["orders"]),
            "positions_open": sum(p.get("market") == "crypto" for p in d["positions"])}
    return tr, un, meta


def day_t(r: pd.Series, day: pd.Series) -> tuple[float, int]:
    """Mean of r with a t-statistic clustered by day (sum per day, then the day sums' spread)."""
    g = r.groupby(day.values).sum()
    n, k = len(r), len(g)
    if k < 2 or n == 0:
        return float("nan"), k
    m = r.mean()
    resid = (r - m).groupby(day.values).sum()
    se = np.sqrt((resid ** 2).sum() * k / (k - 1)) / n
    return float(m / se) if se > 0 else float("nan"), k


def boot_ci(r: np.ndarray, day: np.ndarray, n: int = 5000, seed: int = 0) -> tuple[float, float, float]:
    """Day-block bootstrap of the mean: resample whole days. Returns (2.5%, 97.5%, share of draws <= 0)."""
    rng = np.random.default_rng(seed)
    days = np.unique(day)
    idx = {d: np.flatnonzero(day == d) for d in days}
    out = np.empty(n)
    for i in range(n):
        pick = rng.choice(days, len(days))
        rows = np.concatenate([idx[d] for d in pick])
        out[i] = r[rows].mean()
    return float(np.quantile(out, 0.025)), float(np.quantile(out, 0.975)), float((out <= 0).mean())


if __name__ == "__main__":  # self-check of the clustered t and the bootstrap on a hand-made case
    r = pd.Series([1.0, -1.0, 2.0, 0.0])
    t, k = day_t(r, pd.Series([0, 0, 1, 1]))
    assert k == 2 and np.isfinite(t)
    lo, hi, p0 = boot_ci(np.array([1.0, 1.0, 1.0]), np.array([0, 1, 2]), n=50)
    assert lo == hi == 1.0 and p0 == 0.0
    tr, un, meta = load()
    print(meta)
