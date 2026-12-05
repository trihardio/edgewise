"""Stage 4: the protocol's validation checks for one version (validation entries 2023-05-01 .. 2024-06-30):
  random   200 draws each, same side, stop rule and exits, one trade per actual trade (seed 7):
           any day  = the same coin, a random validation hour when it was a member with $1M+ a day
           same day = a random other coin (member, $1M+ a day) at a random hour of the same signal day
  t        mean R by entry day, >= 2.5;  years: mean R > 0 in 2023 (May-Dec) and 2024 (Jan-Jun)
  steps    every threshold one grid step either way, the look-back and the wait to their sibling, every exit
           parameter one step (ATR stop mult +-1, swing buffer +-0.5 ATR, time stop 24 -> 16/36, 72 -> 48/108,
           target rr2 -> rr2.5, rr3 -> rr2.5/rr3.5, trail mult +-0.5): each must stay > 0
  w/o best 3 coins, w/o best 3 months, 2x costs: each > 0;  plain twin: the version's mean R must be higher
  demo     edgewise.backtest.batch.demo_account ($10k, config/risk.yaml), validation trades
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import search as S  # noqa: E402
import sim  # noqa: E402

from edgewise.backtest import batch  # noqa: E402

TS_STEP = {24: (16, 36), 72: (48, 108)}


def _fam(f: str) -> tuple[str, str]:
    i = len(f.rstrip("0123456789"))
    return f[:i], f[i:]


def neighbours(v: dict) -> list[dict]:
    spec = S.CELLS["ideas"][v["idea"]]
    grid, out = spec["grid"], []
    for i, (f, op, thr) in enumerate(v["conds"]):
        fam, L = _fam(f)
        vals = grid[fam]
        k = vals.index(thr)
        for kk in (k - 1, k + 1):
            if 0 <= kk < len(vals):
                out.append({**v, "conds": [*v["conds"][:i], [f, op, vals[kk]], *v["conds"][i + 1:]], "step": f"{f}={vals[kk]}"})
    Ls = grid["L"]
    Lnow = next((_fam(f)[1] for f, _, _ in v["conds"] if _fam(f)[1]), None)
    if Lnow is not None:
        for L2 in Ls:
            if str(L2) != Lnow:
                out.append({**v, "conds": [[_fam(f)[0] + str(L2) if _fam(f)[1] else f, op, t] for f, op, t in v["conds"]],
                            "step": f"L={L2}"})
    for w2 in grid["wait"]:
        if w2 != v["wait"]:
            out.append({**v, "wait": w2, "step": f"wait={w2}"})
    typ, m = v["stop"]
    for m2 in ((m - 1, m + 1) if typ == "atr" else (m - 0.5, m + 0.5)):
        out.append({**v, "stop": [typ, m2], "step": f"stop={typ}{m2}"})
    x = v["x"]
    for ts in TS_STEP[x["ts"]]:
        out.append(_x(v, ts=ts))
    if x["tg"].startswith("rr"):
        k = float(x["tg"][2:])
        for k2 in ([2.5] if k == 2 else [k - 0.5, k + 0.5]):
            out.append(_x(v, tg=f"rr{k2:g}"))
    if x.get("trail"):
        tm, after = x["trail"]
        for tm2 in (tm - 0.5, tm + 0.5):
            out.append(_x(v, trail=[tm2, after]))
    return out


def _x(v: dict, **kw) -> dict:
    x = {**copy.deepcopy(v["x"]), **kw}
    x["id"] = v["x"]["id"] + "|" + ",".join(f"{a}={b}" for a, b in kw.items())
    return {**v, "x": x, "step": ",".join(f"{a}={b}" for a, b in kw.items())}


def val_r(ctx: S.Ctx, v: dict, cm: float = 1.0) -> tuple[float, int]:
    T = S.trades(ctx, v, cm)
    r = T.loc[T["set"] == "val", "r"]
    return (float(r.mean()) if len(r) else float("nan")), len(r)


def random_checks(ctx: S.Ctx, v: dict, Tv: pd.DataFrame, n_draws: int = 200, seed: int = 7) -> dict:
    P = ctx.P
    side = 1 if v["side"] == "L" else -1
    rng = np.random.default_rng(seed)
    win = P.window("val")
    elig = np.flatnonzero(win & P.member & P.liq & np.isfinite(P.c) & (np.arange(P.n) + 1 <= P.end)
                          & np.isfinite(P.atr14) & np.isfinite(P.hh24))
    sig = Tv["ent"].to_numpy() - 1
    by_code = {c: elig[P.code[elig] == c] for c in np.unique(P.code[sig])}
    day_e = P.day[elig]
    by_day = {d: elig[day_e == d] for d in np.unique(P.day[sig])}
    A = np.empty((n_draws, len(sig)), np.int64)
    Sd = np.full((n_draws, len(sig)), -1, np.int64)
    for i, j in enumerate(sig):
        A[:, i] = rng.choice(by_code[P.code[j]], n_draws)
        pool = by_day[P.day[j]]
        pool = pool[P.code[pool] != P.code[j]]
        if len(pool):
            Sd[:, i] = rng.choice(pool, n_draws)
    actual = float(Tv["r"].mean())

    def means(J: np.ndarray) -> np.ndarray:
        flat = J.ravel()
        okm = flat >= 0
        fj = np.where(okm, flat, elig[0])
        res = sim.simulate(P, fj + 1, side, ctx.dist(fj, side, v["stop"]), v["x"])
        r = np.where(okm, res["r"], np.nan).reshape(J.shape)
        return np.nanmean(r, axis=1)

    a, s = means(A), means(Sd)
    return {"actual": actual, "any_day": float(np.mean(a < actual)), "same_day": float(np.nanmean(s < actual)),
            "any_mean": float(np.nanmean(a)), "same_mean": float(np.nanmean(s))}


def demo(ctx: S.Ctx, T: pd.DataFrame, side: int) -> dict | None:
    P = ctx.P
    rows = [{"entry_time": int(P.tns[e]), "exit_time": int(P.tns[e + k]) + 3600 * 10**9, "symbol": s, "entry": float(px),
             "stop": float(px - side * d), "pct": float(p), "r": float(r)}
            for e, k, s, px, d, p, r in zip(T["ent"], T["k"], T["sym"], T["e"], T["dist"], T["pct"], T["r"], strict=True)]
    d = batch.demo_account(rows, 10_000.0, 0, "crypto")
    return None if d is None else {k: d.get(k) for k in ("return_pct", "max_drawdown_pct", "taken", "skipped", "end")
                                   if k in d} or d


def full(ctx: S.Ctx, v: dict, draws: int = 200, with_steps: bool = True) -> dict:
    side = 1 if v["side"] == "L" else -1
    T = S.trades(ctx, v)
    Tv, Tt = T[T["set"] == "val"], T[T["set"] == "train"]
    out = {"id": v["id"], "train": S.basic(ctx, Tt, S.TRAIN_YEARS), "val": S.basic(ctx, Tv, S.VAL_YEARS)}
    if len(Tv) < 5:
        return out
    tw = S.twin(v)
    Tw = S.trades(ctx, tw)
    out["twin_val"] = S.basic(ctx, Tw[Tw["set"] == "val"], S.VAL_YEARS)
    out["twin_train"] = S.basic(ctx, Tw[Tw["set"] == "train"], S.TRAIN_YEARS)
    out["val_2x"] = val_r(ctx, v, 2.0)[0]
    out["random"] = random_checks(ctx, v, Tv, draws)
    out["demo_val"] = demo(ctx, Tv, side)
    out["avg_win_pct"] = float(Tv.loc[Tv["r"] > 0, "pct"].mean()) if (Tv["r"] > 0).any() else None
    vv = out["val"]
    with_steps = with_steps and vv.get("r", -1) > 0   # a version at or below 0 fails anyway: its steps are not run
    if with_steps:
        out["steps"] = {n.get("step"): val_r(ctx, n) for n in neighbours(v)}
    yrs = vv.get("years", {})
    checks = {
        "random_any>=95": out["random"]["any_day"] >= 0.95,
        "random_same>=95": out["random"]["same_day"] >= 0.95,
        "t>=2.5": (vv.get("t") or 0) >= 2.5,
        "each_year>0": all(yrs.get(y, [0, -1])[1] > 0 for y in (2023, 2024)),
        "wo3coins>0": (vv.get("r_wo3coins") or -1) > 0,
        "wo3months>0": (vv.get("r_wo3months") or -1) > 0,
        "2x>0": out["val_2x"] > 0,
        "beats_twin": vv["r"] > (out["twin_val"].get("r") if out["twin_val"].get("n") else -np.inf),
    }
    checks["steps>0"] = with_steps and all((r if r == r else -1) > 0 for r, _ in out["steps"].values())
    out["checks"] = checks
    out["pass"] = all(checks.values())
    return out


if __name__ == "__main__":
    ctx = S.Ctx()
    surv = json.loads((lib.OUT / "survivors.json").read_text())
    for rec in surv:
        res = full(ctx, rec["v"])
        lib.log({"id": rec["id"], "v": rec["v"], **res}, "validation.jsonl")
        print(rec["id"], res.get("pass"), {k: v for k, v in (res.get("checks") or {}).items() if not v})
