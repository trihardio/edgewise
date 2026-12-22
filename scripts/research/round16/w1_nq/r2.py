"""R2 refinement versions (PREREG R2), chosen after R1 from design numbers only (choices and reasons: report.md).

15 versions: F-IM on I1 (G1, G3 + stack), F-ORB on O1 (G4, G1, G5 + stack), F-SB-P on P1 (G1, G3, G5 + stack),
F-SB-S on S3 (G1, G4 + stack), F-MIM on M3 (G1). A stack is run only if at least one lever is kept (KEPT below,
filled from the R2 design table; a stack with no kept lever is not run and not counted).
"""

from __future__ import annotations

import pandas as pd

import common as C
import fams as F
import im as IM
import versions as V


def _regime_of(inst, i):
    g = C.grid(inst)
    day = C.bars(inst).index[i].tz_convert(C.NY).date()
    j = g["days"].get_indexer([day])[0]
    return g["regime"][j] if j >= 0 else "none"


def reg_agree(build):
    def b(inst, f):
        return [s for s in build(inst, f) if IM.side_ok(_regime_of(inst, s.i), s.side)]
    return b


def cost_cap(build, cap=0.10):
    def b(inst, f):
        c = C.bars(inst).close.to_numpy(float)
        cs = C.cost_side(inst)
        out = []
        for s in build(inst, f):
            ref = c[s.i] if s.kind == "market" else s.level
            risk = abs(ref - s.stop)
            if risk > 0 and 2 * cs(ref) / risk <= cap:  # priced at the reference (fractional costs in phase 2)
                out.append(s)
        return out
    return b


def chain(build, *wraps):
    for w in wraps:
        build = w(build)
    return build


P1 = V.R1["P1"][2]
S3 = V.R1["S3"][2]
O1 = V.R1["O1"][2]
M3 = V.R1["M3"][2]
P1_G3 = lambda i, f: F.powell(i, "E1", False, window_end=59, day_filter=f)  # noqa: E731  triggers 10:00-10:29
P1_G5 = lambda i, f: F.powell(i, "E1", False, day_filter=f, target_mode="2r")  # noqa: E731
O1_G5 = lambda i, f: F.orb(i, 5, "A", f, rr=3.0)  # noqa: E731

R2 = {
    "I1g1": ("IM", ["NQ", "ES"], ("im", dict(step=30, regime_agree=True)), None),
    "I1g3": ("IM", ["NQ", "ES"], ("im", dict(step=30, last_check=330)), None),  # no new entries after 15:00
    "O1g4": ("ORB", ["NQ", "ES"], cost_cap(O1), None),
    "O1g1": ("ORB", ["NQ", "ES"], reg_agree(O1), None),
    "O1g5": ("ORB", ["NQ", "ES"], O1_G5, None),
    "P1g1": ("SB-P", ["NQ"], reg_agree(P1), None),
    "P1g3": ("SB-P", ["NQ"], P1_G3, None),
    "P1g5": ("SB-P", ["NQ"], P1_G5, None),
    "S3g1": ("SB-S", ["NQ"], reg_agree(S3), None),
    "S3g4": ("SB-S", ["NQ"], cost_cap(S3), None),
    "M3g1": ("MIM", ["NQ", "ES"], reg_agree(M3), None),
}

# stacks: filled after the R2 lever table (PREREG: kept = +0.03R on design mean and >= 100 trades, >= 30 for SB-P)
KEPT: dict[str, list[str]] = {}


def stack(fam_key: str):
    kept = KEPT.get(fam_key, [])
    if fam_key == "I1":
        kw = dict(step=30)
        if "g1" in kept:
            kw["regime_agree"] = True
        if "g3" in kept:
            kw["last_check"] = 330
        return ("IM", ["NQ", "ES"], ("im", kw), None)
    base = {"O1": (O1, "ORB", ["NQ", "ES"]), "P1": (P1, "SB-P", ["NQ"]), "S3": (S3, "SB-S", ["NQ"])}[fam_key]
    build, fam, insts = base
    if "g5" in kept:
        build = {"O1": O1_G5, "P1": P1_G5}[fam_key]
    if fam_key == "P1" and "g3" in kept:
        build = (lambda i, f: F.powell(i, "E1", False, window_end=59, day_filter=f,
                                       target_mode="2r" if "g5" in kept else "dol"))
    wraps = [w for k, w in (("g1", reg_agree), ("g4", cost_cap)) if k in kept]
    return (fam, insts, chain(build, *wraps), None)


for _k in KEPT:
    if KEPT[_k]:
        R2[f"{_k}stack"] = stack(_k)

V.VERSIONS.update(R2)
_ = pd
