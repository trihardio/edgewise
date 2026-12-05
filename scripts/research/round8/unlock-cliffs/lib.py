"""Round 8, unlock-cliffs: shared loaders with the holdout guard (crypto holdout = anything dated 2024-07-01 or later).

Sources
- DefiLlama emissions snapshot (free static JSON, fetched 2026-12-05 by the round-8 scout from
  https://defillama-datasets.llama.fi/emissions/<slug>), copied untouched to data/cache/defillama_emissions/.
  It is TODAY's schedule of each protocol, not what was known on each date (see pit_check.py).
- Binance USDT-M perp 1h candles (data.binance.vision via scripts/research/crypto_perp_data.py) resampled to UTC days.
- Binance funding settlements (data/cache/binance_vision/funding*, via crypto_pit_data.fetch_funding).

Guard: every perp / funding parquet is read with a filter `time < CUT` (rows from the holdout never leave the file) and
asserted again. `design_events()` keeps only cliffs dated before CUT and the cumulative-unlocked series before CUT.
A design event is used only when its EXIT day is before CUT (checked in events.py).
"""

from __future__ import annotations

import collections
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
CUT = pd.Timestamp("2024-07-01", tz="UTC")
EM = ROOT / "data" / "cache" / "defillama_emissions"
BV = ROOT / "data" / "cache" / "binance_vision"
OUT = ROOT / "data" / "results" / "research" / "round8" / "unlock-cliffs"
OUT.mkdir(parents=True, exist_ok=True)
DAY = 86400
INSIDER_CATS = {"insiders", "privateSale"}


def _read(path: Path, col: str, cut: pd.Timestamp = CUT) -> pd.DataFrame | None:
    if not path.exists():
        return None
    d = pd.read_parquet(path, filters=[(col, "<", cut)])
    assert d.empty or d.index.max() < cut, f"holdout leak {path}"
    return None if d.empty else d


def perp_daily(sym: str, cut: pd.Timestamp = CUT) -> pd.DataFrame | None:
    """UTC daily bars of a USDT-M perp from traded 1h candles (quote volume > 0): open = first traded hour's open."""
    h = _read(BV / "perp_1h" / f"{sym}.parquet", "time", cut)
    if h is None:
        return None
    h = h[h["quote_volume"] > 0]
    if h.empty:
        return None
    g = h.resample("1D")
    d = pd.DataFrame({"open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(),
                      "close": g["close"].last(), "qv": g["quote_volume"].sum(), "hours": g["open"].count()})
    return d[d["hours"] > 0]


def funding_cum(sym: str, cut: pd.Timestamp = CUT) -> pd.Series | None:
    """Cumulative sum of funding settlement rates (a fraction per settlement), index = settlement time, < cut."""
    for sub in ("funding", "funding_archive"):
        d = _read(BV / sub / f"{sym}.parquet", "t", cut)
        if d is not None:
            r = d["rate"].sort_index()
            return r[~r.index.duplicated(keep="last")].cumsum()
    return None


def fund_between(fc: pd.Series | None, t0: pd.Timestamp, t1: pd.Timestamp) -> float:
    """Sum of settlement rates in [t0, t1) (round-7 convention: settlements strictly before each open). NaN when the
    history does not cover t0."""
    if fc is None or fc.empty or t0 < fc.index[0] - pd.Timedelta("8h"):
        return np.nan
    ix = fc.index
    a = ix.searchsorted(t0, side="left") - 1
    b = ix.searchsorted(t1, side="left") - 1
    va = fc.iloc[a] if a >= 0 else 0.0
    vb = fc.iloc[b] if b >= 0 else 0.0
    return float(vb - va)


def atr14(d: pd.DataFrame) -> pd.Series:
    """Wilder ATR(14) of daily bars; value at day i uses bars up to and including i (use the prior day's for an
    entry at day i's open)."""
    pc = d["close"].shift()
    tr = pd.concat([d["high"] - d["low"], (d["high"] - pc).abs(), (d["low"] - pc).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()


def _label_cats(j: dict) -> dict[str, str]:
    return {lab.strip().lower(): cat for cat, labs in (j.get("categories") or {}).items() for lab in labs}


def parse_protocol(path: Path, cut: pd.Timestamp | None = CUT) -> dict | None:
    """One protocol: gecko id, daily cumulative unlocked supply (sum over documented labels; the value at day D 00:00
    is the state at the START of day D), and cliff allocations by UTC day. With `cut`, nothing dated >= cut is kept."""
    j = json.loads(path.read_text())
    labs = (j.get("documentedData") or {}).get("data") or []
    if not labs:
        return None
    lim = None if cut is None else int(cut.timestamp())
    cum: dict[int, float] = collections.defaultdict(float)
    for lab in labs:
        for p in lab["data"]:
            if lim is None or p["timestamp"] < lim:
                cum[p["timestamp"]] += p.get("unlocked") or 0.0
    lc = _label_cats(j)
    cliffs = []
    remapped = 0
    for e in (j.get("metadata") or {}).get("unlockEvents") or []:
        if lim is not None and e["timestamp"] >= lim:
            continue
        for c in e.get("cliffAllocations") or []:
            cat = c.get("category")
            if cat in (None, "Uncategorized"):
                m = lc.get((c.get("recipient") or "").strip().lower())
                if m:
                    cat, remapped = m, remapped + 1
            cliffs.append((e["timestamp"] // DAY, float(c["amount"] or 0.0), cat or "Uncategorized", c.get("recipient")))
    ts = np.array(sorted(cum), dtype=np.int64)
    return {"slug": path.stem, "name": j.get("name"), "gecko": j.get("gecko_id"), "ts": ts,
            "cum": np.array([cum[t] for t in ts]), "cliffs": cliffs, "remapped": remapped,
            "total": (j.get("metadata") or {}).get("total")}


def cum_before(p: dict, day: int) -> float:
    """Unlocked supply at the start of UTC day `day` (last documented point at or before day*86400)."""
    i = p["ts"].searchsorted(day * DAY, side="right") - 1
    return float(p["cum"][i]) if i >= 0 else 0.0


def protocols(cut: pd.Timestamp | None = CUT) -> list[dict]:
    out = []
    for f in sorted(EM.glob("*.json")):
        if f.name in ("cg_list.json", "breakdown.json"):
            continue
        p = parse_protocol(f, cut)
        if p:
            out.append(p)
    return out


def coin_days(p: dict) -> list[dict]:
    """Cliffs merged by coin-day: total amount, insider share (insiders + privateSale), pct of unlocked supply at the
    start of the day. Days with nothing unlocked before them (TGE) get pct None."""
    by: dict[int, list] = collections.defaultdict(list)
    for d, a, cat, rec in p["cliffs"]:
        by[d].append((a, cat, rec))
    rows = []
    for d in sorted(by):
        amt = sum(a for a, _, _ in by[d])
        if amt <= 0:
            continue
        ins = sum(a for a, c, _ in by[d] if c in INSIDER_CATS)
        cats = collections.Counter()
        for a, c, _ in by[d]:
            cats[c] += a
        prev = cum_before(p, d)
        rows.append({"day": d, "amt": amt, "prev": prev, "pct": (100 * amt / prev if prev > 0 else None),
                     "ins_share": ins / amt, "cats": dict(cats), "top_cat": cats.most_common(1)[0][0]})
    return rows


def isolated(rows: list[dict], x: float, gap: int = 30) -> list[dict]:
    """Coin-days with pct >= x and no other pct >= x coin-day of the same coin in the previous `gap` days."""
    q = [r for r in rows if r["pct"] is not None and r["pct"] >= x]
    days = [r["day"] for r in q]
    return [r for r in q if not any(r["day"] - gap <= o < r["day"] for o in days)]


def mapping() -> dict[str, tuple[str, str]]:
    """slug -> (gecko id, Binance perp) from the hand-checked mapping.tsv."""
    out = {}
    for ln in (Path(__file__).parent / "mapping.tsv").read_text().splitlines():
        if ln and not ln.startswith("#") and not ln.startswith("slug\t"):
            slug, gecko, perp = ln.split("\t")[:3]
            assert slug not in out and perp not in {v[1] for v in out.values()}, f"duplicate {slug} {perp}"
            out[slug] = (gecko, perp)
    return out


def cluster_boot(vals: np.ndarray, groups: np.ndarray, n: int = 5000, seed: int = 7) -> tuple[float, float]:
    """95% percentile interval of the mean, resampling whole groups (entry weeks) with replacement."""
    if len(vals) < 2:
        return (np.nan, np.nan)
    rng = np.random.default_rng(seed)
    u, inv = np.unique(groups, return_inverse=True)
    s = np.bincount(inv, weights=vals)
    c = np.bincount(inv)
    k = rng.integers(0, len(u), size=(n, len(u)))
    means = s[k].sum(1) / c[k].sum(1)
    return (float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5)))
