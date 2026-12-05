"""Stage 3: score every pre-registered version (OUT/cells.json, frozen before this file first ran) on TRAINING only,
log each one (versions.jsonl), and pass those that clear the training bar to validation (checks.py).

Version = idea x event kind x flow condition (look-back, thresholds, wait) x exit. The plain twin of a version = the
same event kind, side, stop and exit with no flow condition and no wait (entry at the bar after the event).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import panel as pn  # noqa: E402
import sim  # noqa: E402

CELLS = json.loads((lib.OUT / "cells.json").read_text())
TRAIN_YEARS = (lib.TRAIN_END - pd.Timestamp("2020-09-01", tz="UTC")).days / 365.25
VAL_YEARS = (lib.CUT - lib.VAL_START).days / 365.25


class Ctx:
    def __init__(self) -> None:
        self.P = pn.Panel()
        E = pd.read_parquet(lib.OUT / "events.parquet").reset_index(names="eid")
        E["j0"] = self.P.index_of(E["sym"].to_numpy(), E["t"])
        assert (E["j0"] >= 0).all()
        self.E = E
        F = pd.read_parquet(lib.OUT / "flows.parquet")
        self.F = {c: F.pivot(index="eid", columns="w", values=c).reindex(E["eid"]).to_numpy()
                  for c in F.columns if c not in ("eid", "w")}
        self._maps: dict = {}

    def kind_rows(self, kind: str) -> np.ndarray:
        return np.flatnonzero(self.E["kind"].to_numpy() == kind)

    def dist(self, j: np.ndarray, side: int, stop: list) -> np.ndarray:
        P = self.P
        typ, m = stop
        if typ == "atr":
            return m * P.atr14[j]
        if side == -1:
            return P.hh24[j] - P.c[j] + m * P.atr14[j]
        return P.c[j] - P.ll24[j] + m * P.atr14[j]

    def tmap(self, kind: str, side: int, stop: list, x: dict, cm: float = 1.0, rf: bool = True) -> dict[str, np.ndarray]:
        """Trade outcome of every event of `kind` entered after decision offset w = 0..12 (arrays events x 13)."""
        key = (kind, side, json.dumps(stop), x["id"], cm, rf)
        if key not in self._maps:
            P, rows = self.P, self.kind_rows(kind)
            j0 = self.E["j0"].to_numpy()[rows]
            W = 13
            out = {k: np.full((len(rows), W), np.nan) for k in ("r", "k", "pct", "e", "dist")}
            for w in range(W):
                j = j0 + w
                ok = (j + 1 <= P.end[j0])
                jj = np.where(ok, j, j0)
                dist = np.where(ok, self.dist(jj, side, stop), np.nan)
                res = sim.simulate(P, jj + 1, side, dist, x, cm, rf)
                for k in ("r", "k", "pct", "e"):
                    out[k][:, w] = np.where(ok, res[k], np.nan)
                out["dist"][:, w] = dist
            self._maps[key] = out
        return self._maps[key]


def cond(ctx: Ctx, rows: np.ndarray, c: dict) -> np.ndarray:
    """Boolean (events x 13): the flow condition at each decision offset, False beyond the wait or with NaN readings."""
    n = len(rows)
    m = np.ones((n, 13), bool)
    for f, op, thr in c.get("conds", []):
        a = ctx.F[f][rows]
        if a.shape[1] < 13:   # lead features exist at w = 0 only
            a = np.concatenate([a, np.full((n, 13 - a.shape[1]), np.nan)], axis=1)
        with np.errstate(invalid="ignore"):
            m &= (a <= thr) if op == "<=" else (a >= thr)
    m[:, c.get("wait", 0) + 1:] = False
    return m


def trades(ctx: Ctx, v: dict, cm: float = 1.0, real_funding: bool = True) -> pd.DataFrame:
    """Taken trades of version `v` (train, gap and validation), one position per coin."""
    P = ctx.P
    side = 1 if v["side"] == "L" else -1
    rows = ctx.kind_rows(v["kind"])
    M = ctx.tmap(v["kind"], side, v["stop"], v["x"], cm, real_funding)
    m = cond(ctx, rows, v)
    has = m.any(axis=1)
    w = m.argmax(axis=1)
    sel = np.flatnonzero(has)
    ws = w[sel]
    r = M["r"][sel, ws]
    j0 = ctx.E["j0"].to_numpy()[rows][sel]
    ent = j0 + ws + 1
    k = np.nan_to_num(M["k"][sel, ws]).astype(np.int64)
    keep = sim.sequence(P, ent, k, r)
    ent, r, k, ws = ent[keep], r[keep], k[keep], ws[keep]
    t = P.tns[ent]
    s = np.where(t < lib.TRAIN_END.value, "train", np.where(t >= lib.VAL_START.value, "val", "gap"))
    e, d_ = M["e"][sel, w[sel]][keep], M["dist"][sel, w[sel]][keep]
    return pd.DataFrame({"ent": ent, "r": r, "k": k, "w": ws, "set": s, "pct": M["pct"][sel, w[sel]][keep],
                         "e": e, "dist": d_, "sym": P.sym[ent]})


def t_by_day(r: np.ndarray, day: np.ndarray) -> float:
    if len(r) < 3:
        return float("nan")
    s = pd.Series(r).groupby(day).mean().to_numpy()
    if len(s) < 3 or s.std(ddof=1) == 0:
        return float("nan")
    return float(s.mean() / (s.std(ddof=1) / np.sqrt(len(s))))


def basic(ctx: Ctx, T: pd.DataFrame, span: float) -> dict:
    P = ctx.P
    out = {"n": len(T)}
    if not len(T):
        return out
    r, ent = T["r"].to_numpy(), T["ent"].to_numpy()
    wins, losses = r[r > 0], -r[r <= 0]
    aw, al = (wins.mean() if len(wins) else 0.0), (losses.mean() if len(losses) else 0.0)
    out |= {"r": float(r.mean()), "win": float((r > 0).mean()), "be_win": float(al / (aw + al)) if aw + al > 0 else None,
            "per_year": round(len(T) / span, 1), "t": t_by_day(r, P.day[ent]), "days": int(len(np.unique(P.day[ent]))),
            "coins": int(T["sym"].nunique()), "pct": float(T["pct"].mean()),
            "pf": float(wins.sum() / losses.sum()) if losses.sum() > 0 else None}
    yr = P.year[ent]
    out["years"] = {int(y): [int((yr == y).sum()), float(r[yr == y].mean())] for y in np.unique(yr)}
    by_c = pd.Series(r).groupby(P.sym[ent]).sum().sort_values(ascending=False)
    keep = ~np.isin(P.sym[ent], by_c.index[:3])
    out["r_wo3coins"] = float(r[keep].mean()) if keep.any() else None
    by_m = pd.Series(r).groupby(P.month[ent]).sum().sort_values(ascending=False)
    keep = ~np.isin(P.month[ent], by_m.index[:3])
    out["r_wo3months"] = float(r[keep].mean()) if keep.any() else None
    return out


def twin(v: dict) -> dict:
    return {**v, "conds": [], "wait": 0, "id": f"{v['idea']}-plain-{v['kind']}-{v['sx']}"}


def versions() -> list[dict]:
    """Every version of cells.json, in a fixed order."""
    out = []
    for idea, spec in CELLS["ideas"].items():
        for kind in spec["kinds"]:
            for ci, c in enumerate(spec["conditions"]):
                for xi, xs in enumerate(CELLS["exits"]):
                    v = {"idea": idea, "side": spec["side"], "kind": kind, "conds": c["conds"], "wait": c["wait"],
                         "stop": xs["stop"], "x": xs["x"], "sx": xs["x"]["id"]}
                    v["id"] = f"{idea}-{kind}-c{ci}-{xs['x']['id']}"
                    out.append(v)
    return out


def main() -> None:
    ctx = Ctx()
    V = versions()
    seen_twins: dict[str, dict] = {}
    bar = CELLS["training_bar"]
    surv = []
    for v in V:
        tw = twin(v)
        if tw["id"] not in seen_twins:
            Tt = trades(ctx, tw)
            tw_tr = basic(ctx, Tt[Tt["set"] == "train"], TRAIN_YEARS)
            seen_twins[tw["id"]] = tw_tr
            lib.log({"id": tw["id"], "v": tw, "train": tw_tr}, "versions.jsonl")
        T = trades(ctx, v)
        tr = basic(ctx, T[T["set"] == "train"], TRAIN_YEARS)
        rec = {"id": v["id"], "v": v, "train": tr, "twin_train_r": seen_twins[tw["id"]].get("r")}
        ok = (tr["n"] >= bar["min_n"] and tr["r"] > bar["min_r"] and (tr["t"] or 0) >= bar["min_t"]
              and tr["r"] - (rec["twin_train_r"] if rec["twin_train_r"] is not None else 0) >= bar["beat_twin_by"])
        if ok:
            T2 = trades(ctx, v, cm=2.0)
            r2 = T2.loc[T2["set"] == "train", "r"].mean()
            rec["train_r_2x"] = float(r2)
            ok = r2 > 0
        rec["pass_train"] = bool(ok)
        lib.log(rec, "versions.jsonl")
        if ok:
            surv.append(rec)
    n_all = len(V) + len(seen_twins)
    print("versions scored", n_all, "(", len(V), "flow versions +", len(seen_twins), "plain twins ), training survivors",
          len(surv))
    for idea in CELLS["ideas"]:
        s = sorted((x for x in surv if x["v"]["idea"] == idea), key=lambda x: -x["train"]["t"])
        print(idea, "survivors", len(s), [(x["id"], x["train"]["n"], round(x["train"]["r"], 3), round(x["train"]["t"], 2))
                                          for x in s[:5]])
    (lib.OUT / "survivors.json").write_text(json.dumps(surv, default=str))


if __name__ == "__main__":
    main()
