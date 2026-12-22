"""Version registry (PREREG R1 + R2) and the runner for one version on one split."""

from __future__ import annotations

import datetime as dt

import numpy as np
import pandas as pd

import common as C
import fams as F
import im as IM

SPLIT_LO = {"design": dt.date(2017, 1, 1), "valid": dt.date(2023, 1, 1)}
SPLIT_HI = {"design": dt.date(2023, 1, 1), "valid": dt.date(2027, 1, 1)}


def split_filter(split: str, extra=None):
    lo, hi = SPLIT_LO[split], SPLIT_HI[split]

    def f(inst, d):
        day = C.grid(inst)["days"][d]
        if not (lo <= day < hi):
            return False
        return extra(inst, d) if extra is not None else True
    return f


# each entry: family, instruments, builder(inst, day_filter) -> signals | ("im", kwargs), manage
R1 = {
    "P1": ("SB-P", ["NQ"], lambda i, f: F.powell(i, "E1", False, day_filter=f), None),
    "P2": ("SB-P", ["NQ"], lambda i, f: F.powell(i, "E1", True, day_filter=f), None),
    "P3": ("SB-P", ["NQ"], lambda i, f: F.powell(i, "E2", True, day_filter=f), None),
    "P4": ("SB-P", ["NQ"], lambda i, f: F.powell(i, "E3", True, day_filter=f), None),
    "P5": ("SB-P", ["NQ"], lambda i, f: F.powell(i, "E1", True, stop_mode="rr5", day_filter=f), None),
    "P6": ("SB-P", ["NQ"], lambda i, f: F.powell(i, "E1", True, day_filter=f), {"be_at_r": 1.0}),
    "S1": ("SB-S", ["NQ"], lambda i, f: F.silver_bullet(i, ("10:00",), "1m", day_filter=f), None),
    "S2": ("SB-S", ["NQ"], lambda i, f: F.silver_bullet(i, ("03:00", "10:00", "14:00"), "1m", day_filter=f), None),
    "S3": ("SB-S", ["NQ"], lambda i, f: F.silver_bullet(i, ("10:00",), "5m", day_filter=f), None),
    "S4": ("SB-S", ["NQ"], lambda i, f: F.silver_bullet(i, ("10:00",), "1m", target="2r", day_filter=f), None),
    "I1": ("IM", ["NQ", "ES"], ("im", dict(step=30)), None),
    "I2": ("IM", ["NQ", "ES"], ("im", dict(step=15)), None),
    "I3": ("IM", ["NQ", "ES"], ("im", dict(step=10)), None),
    "I4": ("IM", ["NQ", "ES"], ("im", dict(step=1)), None),
    "O1": ("ORB", ["NQ", "ES"], lambda i, f: F.orb(i, 5, "A", f), None),
    "O2": ("ORB", ["NQ", "ES"], lambda i, f: F.orb(i, 5, "B", f), None),
    "O3": ("ORB", ["NQ", "ES"], lambda i, f: F.orb(i, 1, "A", f), None),
    "O4": ("ORB", ["NQ", "ES"], lambda i, f: F.orb(i, 10, "A", f), None),
    "O5": ("ORB", ["NQ", "ES"], lambda i, f: F.orb(i, 15, "A", f), None),
    "O6": ("ORB", ["NQ", "ES"], lambda i, f: F.orb(i, 30, "A", f), None),
    "O7": ("ORB", ["NQ", "ES"], lambda i, f: F.orb(i, 15, "B", f), None),
    "M1": ("MIM", ["NQ", "ES"], lambda i, f: F.mim(i, "M1", f), None),
    "M2": ("MIM", ["NQ", "ES"], lambda i, f: F.mim(i, "M2", f), None),
    "M3": ("MIM", ["NQ", "ES"], lambda i, f: F.mim(i, "M3", f), None),
    "M4": ("MIM", ["NQ", "ES"], lambda i, f: F.mim(i, "M4", f), None),
}

VERSIONS = dict(R1)  # R2 entries are added by r2.py


def run_version(name: str, split: str, cost_mult: float = 1.0, reg: dict | None = None) -> pd.DataFrame:
    fam, insts, build, manage = (reg or VERSIONS)[name]
    parts = []
    for inst in insts:
        f = split_filter(split)
        if isinstance(build, tuple):
            tr = IM.run(inst, cost_mult=cost_mult, day_filter=f, **build[1])
        else:
            tr = C.run(inst, build(inst, f), cost_mult=cost_mult, manage=manage)
        if len(tr):
            tr["inst"] = inst
            parts.append(tr)
    if not parts:
        return pd.DataFrame()
    tr = pd.concat(parts, ignore_index=True)
    tr = C.annotate(tr)
    tr["version"] = name
    return tr[tr.split == split].reset_index(drop=True)


def regime_table(tr: pd.DataFrame) -> dict:
    f = tr[tr.filled] if "filled" in tr else tr
    g = f.groupby("regime").r
    return {k: (int(g.size()[k]), round(float(g.mean()[k]), 3)) for k in g.size().index}


def year_table(tr: pd.DataFrame) -> dict:
    f = tr[tr.filled] if "filled" in tr else tr
    g = f.groupby(pd.DatetimeIndex(f.entry_t).year).r
    return {int(k): (int(g.size()[k]), round(float(g.mean()[k]), 3)) for k in g.size().index}


def days_count(tr: pd.DataFrame) -> int:
    f = tr[tr.filled] if "filled" in tr else tr
    return int(pd.DatetimeIndex(f.entry_t).tz_convert(C.NY).normalize().nunique()) if len(f) else 0


def ensure_cols(tr: pd.DataFrame) -> pd.DataFrame:
    if "filled" not in tr:
        tr["filled"] = True
    tr["filled"] = tr["filled"].fillna(False).astype(bool)
    return tr


__all__ = ["VERSIONS", "R1", "run_version", "regime_table", "year_table", "days_count", "ensure_cols", "np"]
