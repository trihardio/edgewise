"""PREREG controls: (a) random entries on another day of the same split, same instrument, regime, side, New York hour,
stop distance in ADR14 units, planned reward:risk and flat-by time; (b) the signal shifted 1-7 days, same minute.
Entries are market orders at the next open (as lit_amd round3). F-IM controls take the forced entry and the F-IM exit.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

import common as C
import im as IM
import versions as V

FLAT = {"SB-P": "14:00", "ORB": "16:00", "MIM": "16:00"}


def _flat_hm(fam: str, sig_ny: pd.Timestamp) -> str:
    if fam == "SB-S":
        w0 = 3 if sig_ny.hour < 6 else (10 if sig_ny.hour < 13 else 14)
        return f"{w0 + 2:02d}:00"
    return FLAT[fam]


def _pool(inst, split, regime):
    g = C.grid(inst)
    f = V.split_filter(split)
    return [d for d in np.flatnonzero(g["tradable"]) if f(inst, d) and g["regime"][d] == regime]


def control_mean(name: str, split: str, tr: pd.DataFrame, mode: str, draws: int, seed: int = 11,
                 cost_mult: float = 1.0) -> tuple[float | None, int]:
    fam, insts, build, manage = V.VERSIONS[name]
    rng = np.random.default_rng(seed)
    f = tr[tr.filled]
    rs = []
    for inst in insts:
        sub = f[f.inst == inst]
        if sub.empty:
            continue
        g = C.grid(inst)
        b = C.bars(inst)
        bt = b.index
        c = b.close.to_numpy(float)
        pools = {}
        for _ in range(draws):
            sigs, forced = [], []
            for x in sub.itertuples():
                sny = pd.Timestamp(x.sig_t).tz_convert(C.NY)
                d0 = g["days"].get_indexer([sny.date()])[0]
                if mode == "random":
                    if x.regime not in pools:
                        pools[x.regime] = _pool(inst, split, x.regime)
                    if not pools[x.regime]:
                        continue
                    d = int(rng.choice(pools[x.regime]))
                    minute = sny.hour * 60 + int(rng.integers(0, 60))
                else:
                    day = pd.Timestamp(sny.date()) + pd.Timedelta(days=int(rng.integers(1, 8)))
                    d = g["days"].get_indexer([day.date()])[0]
                    if d < 0 or not g["tradable"][d] or not V.split_filter(split)(inst, d):
                        continue
                    minute = sny.hour * 60 + sny.minute
                if fam == "IM":
                    step = build[1]["step"]
                    m = minute - 570 + 1  # check minute whose decision bar is `minute`
                    m = int(np.clip(30 + round((m - 30) / step) * step, 30, 360))
                    forced.append((d, m, int(x.side)))
                    continue
                t = (pd.Timestamp(g["days"][d]) + pd.Timedelta(minutes=minute)).tz_localize(C.NY).tz_convert("UTC")
                i = int(np.searchsorted(bt.asi8, t.value))
                if i >= len(bt) - 1 or abs(bt.asi8[i] - t.value) > 5 * 60e9:
                    continue
                k_adr = x.risk / x.adr if x.adr and x.adr > 0 else np.nan
                ref0 = x.stop + x.side * x.risk
                rr = (x.target - ref0) * x.side / x.risk if np.isfinite(x.target) else np.nan
                if not np.isfinite(k_adr):
                    continue
                dist = k_adr * g["ADR"][d]
                ref = c[i]
                stop = ref - x.side * dist
                tgt = ref + x.side * rr * dist if np.isfinite(rr) else np.nan
                flat = C.at(inst, d, _flat_hm(fam, sny))
                if flat <= bt[i]:
                    continue
                sigs.append(C.sim.Signal(i=i, side=int(x.side), kind="market", level=np.nan, stop=stop, target=tgt,
                                         flat_by=flat, tag=mode))
            if fam == "IM":
                ct = IM.run(inst, step=build[1]["step"], cost_mult=cost_mult, forced=forced)
            else:
                ct = C.run(inst, sigs, cost_mult=cost_mult, manage=manage)
            if len(ct):
                rs.append(ct[ct.filled].r.to_numpy(float))
    if not rs:
        return None, 0
    a = np.concatenate(rs)
    return round(float(a.mean()), 4), int(len(a))


def controls(name: str, split: str, tr: pd.DataFrame) -> dict:
    r, nr = control_mean(name, split, tr, "random", 20)
    s, ns = control_mean(name, split, tr, "shift", 5, seed=12)
    return {"random": r, "random_n": nr, "shift": s, "shift_n": ns}
