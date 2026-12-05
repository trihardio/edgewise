"""Pump round 1, IDX agent: signals, trade selection, metrics, random checks, robustness. Uses panel.py + sim.py."""
from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import prereg as PR
from panel import build, day_of
from sim import Cost, Exit, simulate
from edgewise.backtest import batch

OUT = Path(__file__).resolve().parents[4] / "data" / "results" / "research" / "pump_round1" / "idx"
_G = None


def get_G():
    global _G
    if _G is None:
        _G = build()
    return _G


def win_mask(G, win: tuple[str, str]) -> np.ndarray:
    return (G.day >= day_of(win[0])) & (G.day <= day_of(win[1]))


def floor_mask(G, kind: str) -> np.ndarray:
    app = (G.c >= 5) & (G.val20 >= 1e9) & (G.minvol5 > 0)
    return app & (G.val20p >= 1e9) if kind == "strict" else app


def superset(G, idea: str) -> np.ndarray:
    """Candidate signal bars covering every cell and every ladder step of the idea (loosest settings)."""
    base = win_mask(G, (PR.TRAIN[0], PR.VAL[1])) & floor_mask(G, "app")
    if idea == "I1":
        m = base & (G.ret >= 0.06) & (G.vmult >= 2)
    else:
        m = base & (G.ret >= 0.02) & (G.retp <= 0) & ~G.lock_up & ~G.lock_dn & (G.pkm >= 1.4) & (G.dd_prev <= -0.20) \
            & (G.heavy5 >= 1) & (G.vr5 >= 0.8)
    return np.flatnonzero(m)


def sig_mask(G, idea: str, c: np.ndarray, p: dict) -> np.ndarray:
    """Signal condition at candidate bars c (excluding the gap cap, which needs the fill bar: see gap_ok)."""
    m = floor_mask(G, p["floor"])[c]
    if idea == "I1":
        m &= (G.ret[c] >= p["ret_min"]) & (G.vmult[c] >= p["vmult_min"])
        if p["base"] != "none":
            m &= G.base[c] <= p["base"]
        if p["gate"] == "first":
            m &= ~G.pump[c - 1]
        elif p["gate"] == "inpump":
            m &= G.pump[c]
    else:
        m &= (G.pkm[c] >= p["pkm_min"]) & (G.dd_prev[c] <= p["dd_max"]) & (G.heavy5[c] >= p["heavy_min"]) \
            & (G.vr5[c] >= p["vr_min"])
    return m


def exit_of(e: dict) -> Exit:
    return Exit(stop=tuple(e["stop"]), rules=tuple(e["rule"]), tmax=int(e["tmax"]), manage=e["manage"])


def trades(G, cand: np.ndarray, out: dict, mask: np.ndarray, win: tuple[str, str], gap: float | str = "none") -> SimpleNamespace:
    """Apply window, optional gap cap, and the one-position-per-stock rule. Returns trade arrays (sorted by stock, time)."""
    ok = mask & out["ok"] & win_mask(G, win)[cand]
    if gap != "none":
        ok &= (G.o[np.maximum(out["e"], 0)] / G.c[cand] - 1) <= gap
    ix = np.flatnonzero(ok)
    sid, e, x = G.sid[cand[ix]], out["e"][ix], out["x"][ix]
    keep, ls, lx = [], -1, -1
    for k in range(len(ix)):
        if sid[k] != ls:
            ls, lx = sid[k], -1
        if e[k] > lx:
            keep.append(k)
            lx = x[k]
    ix = ix[np.array(keep, int)] if keep else ix[:0]
    t = cand[ix]
    return SimpleNamespace(i=ix, t=t, sid=G.sid[t], e=out["e"][ix], x=out["x"][ix], r=out["r"][ix], pct=out["pct"][ix],
                           E=out["E"][ix], S=out["S"][ix], bars=out["bars"][ix], reason=out["reason"][ix],
                           xblock=out["xblock"][ix], wait=out["wait"][ix], day=G.day[out["e"][ix]], tday=G.day[t],
                           year=G.year[out["e"][ix]], ym=G.ym[out["e"][ix]], n=len(ix))


def t_cluster(r: np.ndarray, groups: np.ndarray) -> float:
    n = len(r)
    if n < 3:
        return float("nan")
    m = r.mean()
    _, inv = np.unique(groups, return_inverse=True)
    s = np.bincount(inv, weights=r - m)
    se = np.sqrt((s**2).sum()) / n
    return float(m / se) if se > 0 else float("nan")


def metrics(T, years: float, by_year: bool = True) -> dict:
    n = T.n
    if n == 0:
        return {"n": 0}
    r, p = T.r, T.pct
    w, l_ = r[r > 0], r[r <= 0]
    aw, al = (w.mean() if len(w) else 0.0), (l_.mean() if len(l_) else 0.0)
    out = {"n": n, "stocks": int(len(np.unique(T.sid))), "days": int(len(np.unique(T.day))), "mean_r": float(r.mean()),
           "win": 100 * len(w) / n, "avg_win_r": float(aw), "avg_loss_r": float(al),
           "be_win": 100 * abs(al) / (aw + abs(al)) if (aw + abs(al)) > 0 else float("nan"),
           "avg_pct": float(p.mean()), "med_pct": float(np.median(p)), "hit10": 100 * float((p >= 10).mean()),
           "t_day": t_cluster(r, T.day), "per_year": n / years, "avg_bars": float(T.bars.mean()),
           "blocked_exits": int((T.xblock > 0).sum()), "waited_entries": int((T.wait > 0).sum())}
    if by_year:
        out["yr"] = {int(y): (int((T.year == y).sum()), float(r[T.year == y].mean())) for y in np.unique(T.year)}
    return out


def demo(G, T) -> dict:
    """The app's demo account (Rp 100 M, risk.yaml) taking these trades; returns {return_pct, max_drawdown_pct, taken}."""
    ts = [{"symbol": G.syms[int(s)], "entry_time": int(d) * 86400, "exit_time": int(G.day[x]) * 86400, "entry": float(E),
           "stop": float(S), "pct": float(pc)} for s, d, x, E, S, pc in zip(T.sid, T.day, T.x, T.E, T.S, T.pct, strict=True)]
    d = batch.demo_account(ts, batch.IDX_EQUITY, 100, "idx") or {}
    return {"return_pct": d.get("return_pct"), "max_dd": d.get("max_drawdown_pct"), "taken": d.get("taken")}


def years_of(win: tuple[str, str]) -> float:
    return (day_of(win[1]) - day_of(win[0]) + 1) / 365.25


# ---- random checks ------------------------------------------------------------------------------------------------
def all_days(G, ex: Exit, cost: Cost, floor: str, win: tuple[str, str]) -> tuple[np.ndarray, dict]:
    m = win_mask(G, win) & floor_mask(G, floor)
    cand = np.flatnonzero(m & (G.end - np.arange(G.n) >= 1))
    return cand, simulate(G, cand, ex, cost)


def draws(G, T, ex: Exit, cost: Cost, floor: str, win: tuple[str, str], n: int = PR.DRAWS, seed: int = PR.SEED,
          pool=None) -> dict:
    """Mean R of n random control sets with the same exits, costs, locks and floors. any-day = a random eligible day of the
    same stock; same-day = a random other eligible stock on the same signal day. One control per real trade."""
    cand, out = pool if pool is not None else all_days(G, ex, cost, floor, win)
    ok = out["ok"]
    cand, r = cand[ok], out["r"][ok]
    rng = np.random.default_rng(seed)
    res = {}
    # any day, same stock
    sid_c = G.sid[cand]
    lo = np.searchsorted(sid_c, T.sid, side="left")
    hi = np.searchsorted(sid_c, T.sid, side="right")
    has = hi > lo
    u = rng.random((n, int(has.sum())))
    pick = lo[has] + np.floor(u * (hi - lo)[has]).astype(int)
    res["any"] = r[pick].mean(axis=1)
    # same day, other stock
    day_c = G.day[cand]
    order = np.argsort(day_c, kind="stable")
    ds = day_c[order]
    dlo = np.searchsorted(ds, T.tday, side="left")
    dhi = np.searchsorted(ds, T.tday, side="right")
    cnt = dhi - dlo
    has2 = cnt >= 2
    # position of the trade's own signal row inside its day group
    own_pos = np.full(len(T.t), -1)
    pos_in_c = np.searchsorted(cand, T.t)
    inv = np.empty(len(cand), int)
    inv[order] = np.arange(len(cand))
    valid = (pos_in_c < len(cand)) & (cand[np.minimum(pos_in_c, len(cand) - 1)] == T.t)
    own_pos[valid] = inv[pos_in_c[valid]] - dlo[valid]
    has2 &= valid
    u2 = rng.random((n, int(has2.sum())))
    k = np.floor(u2 * (cnt[has2] - 1)).astype(int)
    k = k + (k >= own_pos[has2])
    res["same"] = r[order[dlo[has2] + k]].mean(axis=1)
    return res


def pctile(real: float, d: np.ndarray) -> float:
    return 100.0 * float((d < real).mean())
