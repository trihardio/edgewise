"""Champion and challengers, judged live (round 12; rules: scripts/research/brief_r12/PREREG.md part B).

Every run logs the champion's and each challenger's chance of an up move side by side in LOG, before the outcome
exists (the first row for a key is kept, never rewritten). `standings` scores them on the outcomes that came after and
applies the promotion rule written before any live row existed:
  1. at least MIN_N live calls with an outcome,
  2. an exact one-sided McNemar test (challenger right where the champion was wrong, against the reverse) below 0.05
     after a Holm correction across the family's challengers,
  3. a live hit rate above the live share of the commoner side (always up or always down) on the same rows.
A challenger that passes all three makes the call from then on; until then it is "shadow" and never used.
"""

from __future__ import annotations

import os
import tempfile
import threading
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import binom

from edgewise.brief import conformal

ROOT = Path(__file__).resolve().parents[3]
LOG = ROOT / "data" / "brief-shadow.csv"
COLS = ["family", "target", "as_of", "model", "p_up", "made_at"]
MIN_N = {"ihsg_0845": 120, "ihsg_1630": 120, "crypto_1h": 720, "crypto_1d": 120}
ALPHA = 0.05
RULE = ("A challenger makes the call only after {n} live calls with an outcome, beating the champion on an exact "
        "one-sided McNemar test (p < 0.05 after Holm across challengers) and the commoner side on the same rows.")
_lock = threading.Lock()


def config() -> dict[str, Any]:
    """config/brief_challengers.json: per family, each challenger's admission on design (and for the IHSG its look 3
    on the spent period); for crypto the fitted DVOL models. Empty when missing."""
    import json

    try:
        return json.loads((ROOT / "config" / "brief_challengers.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def read() -> pd.DataFrame:
    try:
        return pd.read_csv(LOG)
    except (OSError, pd.errors.EmptyDataError):
        return pd.DataFrame(columns=COLS)


def record(family: str, target: str, as_of: int, probs: dict[str, float], made_at: float) -> None:
    """Add one decision's chances (model name -> chance of up); an existing row for the same key is kept."""
    new = pd.DataFrame([[family, target, int(as_of), m, float(p), float(made_at)] for m, p in probs.items() if np.isfinite(p)],
                       columns=COLS)
    if new.empty:
        return
    with _lock:
        log = read()
        log = new if log.empty else pd.concat([log, new], ignore_index=True)
        log = log.drop_duplicates(["family", "target", "as_of", "model"], keep="first")
        LOG.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=LOG.parent, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            log.to_csv(f, index=False)
        os.replace(tmp, LOG)


def logged(family: str, target: str, as_of: int) -> bool:
    log = read()
    return bool(((log["family"] == family) & (log["target"] == target) & (log["as_of"] == int(as_of))).any())


def holm(p: list[float]) -> list[float]:
    """Holm-adjusted p-values, in the input order."""
    order = np.argsort(p)
    m, out, run = len(p), [1.0] * len(p), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * p[i]))
        out[i] = run
    return out


def _share(k: float, n: int) -> dict[str, Any]:
    return {"n": n, "hit": float(k / n) if n else None, "ci": conformal.wilson(k, n)}


def standings(family: str, target: str, outcomes: pd.Series, log: pd.DataFrame | None = None) -> dict[str, Any]:
    """The live record of the champion and each challenger for one family and target. `outcomes`: the realised move
    (any sign convention: up > 0) indexed by `as_of`; rows without one are not scored."""
    log = read() if log is None else log
    g = log[(log["family"] == family) & (log["target"] == target)]
    wide = g.pivot_table(index="as_of", columns="model", values="p_up", aggfunc="first") if len(g) else pd.DataFrame()
    y = outcomes.reindex(wide.index) if len(wide) else pd.Series(dtype=float)
    done = y.notna() & (y != 0)
    out: dict[str, Any] = {"family": family, "target": target, "min_n": MIN_N[family], "rule": RULE.format(n=MIN_N[family]),
                           "logged": len(wide), "champion": None, "challengers": [], "promoted": None}
    hist = config().get(family, {})
    if family.startswith("ihsg"):  # keyed by challenger; crypto is keyed by side, with one challenger (DVOL)
        out["not_admitted"] = sorted(k for k, v in hist.items() if not v.get("admitted"))
        out["shadow"] = sorted(k for k, v in hist.items() if v.get("admitted"))
    else:
        c = hist.get(target) or {}
        out["not_admitted"], out["shadow"] = (["dvol"], []) if c.get("admitted") is False else ([], [c["name"]] if c else [])
    if "champion" not in wide:
        return out
    up = y[done] > 0
    champ_right = (wide.loc[done, "champion"] > 0.5) == up
    out["champion"] = {**_share(champ_right.sum(), int(done.sum())), "up_share": float(up.mean()) if done.any() else None}
    rows = []
    for name in [c for c in wide.columns if c != "champion"]:
        both = done & wide[name].notna() & wide["champion"].notna()
        u = y[both] > 0
        a, b = (wide.loc[both, "champion"] > 0.5) == u, (wide.loc[both, name] > 0.5) == u
        gain, loss = int((b & ~a).sum()), int((a & ~b).sum())
        n = int(both.sum())
        rows.append({"model": name, **_share(b.sum(), n), "champion_hit": float(a.mean()) if n else None,
                     "commoner": float(max(u.mean(), 1 - u.mean())) if n else None, "right_where_champion_wrong": gain,
                     "wrong_where_champion_right": loss, "p": float(binom.sf(gain - 1, gain + loss, 0.5)) if gain + loss else 1.0,
                     "since": int(wide.index[wide[name].notna()].min()), "status": "shadow"})
    for r, p in zip(rows, holm([r["p"] for r in rows]), strict=True):
        r["p_holm"] = p
        r["passes"] = bool(r["n"] >= MIN_N[family] and p < ALPHA and r["hit"] is not None and r["hit"] > r["commoner"])
    best = min((r for r in rows if r["passes"]), key=lambda r: r["p_holm"], default=None)
    if best:
        best["status"] = "promoted"
        out["promoted"] = best["model"]
    for r in rows:
        h = hist.get(r["model"]) or (hist.get(target) if (hist.get(target) or {}).get("name") == r["model"] else None)
        r["history"] = {k: h[k] for k in ("design", "spent") if h and h.get(k) is not None} or None
    out["challengers"] = rows
    return out


def pick(probs: dict[str, float], st: dict[str, Any]) -> tuple[str, float]:
    """(model, chance) that makes the call: the promoted challenger when there is one and it logged a chance."""
    name = st.get("promoted")
    return (name, probs[name]) if name and name in probs else ("champion", probs["champion"])
