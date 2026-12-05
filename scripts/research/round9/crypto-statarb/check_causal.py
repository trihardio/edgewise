"""Causality check: a decision may not change when later bars are removed, and the check must catch a planted leak.

For cut points T (the day after 20 decision closes of the run being checked, seed 7), every close, volume and funding
row from day T on is blanked, and every open from T + 1 on (the open of T is the fill of a signal on the close of
T - 1). Every entry and exit DECIDED on a close before T must be identical to the full design run. The same check on
a version with a planted one-day leak (S1: z from the next close; S2: the regression window shifted one day forward)
must fail. S1 formations are checked separately on two formation days.

  .venv/bin/python -I scripts/research/round9/crypto-statarb/check_causal.py
"""

import copy
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import s1_pairs as s1  # noqa: E402
import s2_resid as s2  # noqa: E402

P = lib.Panel()


def cut(T: int) -> lib.Panel:
    Q = copy.copy(P)
    Q.O, Q.C, Q.QV, Q.F = P.O.copy(), P.C.copy(), P.QV.copy(), P.F.copy()
    Q.O[T + 1:], Q.C[T:], Q.F[T:] = np.nan, np.nan, np.nan
    Q.QV[T:] = 0
    Q.Ff = np.nan_to_num(Q.F)
    Q.Cf = pd.DataFrame(Q.C).ffill().to_numpy()
    Q.last = np.where(~np.isnan(Q.C), np.arange(Q.N)[:, None], -1).max(axis=0)
    return Q


def key(tr: dict, fields: tuple) -> tuple:
    return tuple(round(tr[f], 9) if isinstance(tr[f], float) else tr[f] for f in fields)


def compare(full: list[dict], part: list[dict], T: int, fields: tuple) -> int:
    """Mismatches among decisions made on closes before T (entry signal day t, exit signal day ts)."""
    ex_f = {key(t, fields + ("x",)) for t in full if t["ts"] < T}
    ex_p = {key(t, fields + ("x",)) for t in part if t["ts"] < T}
    en_f = {key(t, fields) for t in full if t["t"] < T}
    en_p = {key(t, fields) for t in part if t["t"] < T}
    return len(ex_f ^ ex_p) + len(en_f ^ en_p)


def cuts(trades: list[dict], rng) -> list[int]:
    ev = sorted({t["t"] + 1 for t in trades} | {t["ts"] + 1 for t in trades if t["ts"] < P.N - 1})
    return sorted(int(v) for v in rng.choice(ev, 20, replace=False))


out = {}
rng = np.random.default_rng(7)
forms = s1.formations(P, "design", lib.CUT)
F1 = ("F", "a", "b", "side", "e")
for leak in (0, 1):
    full = s1.simulate(P, forms, leak)
    Ts = cuts(full, rng)
    out[f"s1_leak{leak}"] = sum(compare(full, s1.simulate(cut(T), forms, leak), T, F1) for T in Ts)
for F in (forms[10]["F"], forms[30]["F"]):           # formation uses only days before F
    a, b = s1.form_one(F, P), s1.form_one(F, cut(F))
    out[f"s1_formation_{F}_same"] = [(q["a"], q["b"], round(q["p"], 12)) for q in a["sel"]] == \
                                    [(q["a"], q["b"], round(q["p"], 12)) for q in b["sel"]]
F2 = ("c", "side", "e", "bB", "bE")
for leak in (0, 1):
    full, _ = s2.simulate(P, leak)
    Ts = cuts(full, rng)
    out[f"s2_leak{leak}"] = sum(compare(full, s2.simulate(cut(T), leak)[0], T, F2) for T in Ts)
(lib.OUT / "check_causal.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out))
assert out["s1_leak0"] == 0 and out["s2_leak0"] == 0, "a decision changed when later bars were removed"
assert out["s1_leak1"] > 0 and out["s2_leak1"] > 0, "the check missed the planted leak"
assert all(v for k, v in out.items() if k.startswith("s1_formation")), "formation used later bars"
print("causality check ok")
