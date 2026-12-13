"""Tasks 2b and 3: the label choice (one criterion, design only) and the live book under each policy (PREREG).

Book: demo 100,000 USDT, no compounding, P&L on the exit day, no portfolio limits. Swing limit plans: N = 3 a decision
day at 0.3% drawn from the allowed pool (expectation; slots refill from the allowed side), LDS 1%, DNS 0.25%.
Writes out/choice.json, out/book.json, out/book.md.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import bc
import pools

N, LOW = 3, 0.3
LAB = pd.read_csv(bc.OUT / "labels.csv", parse_dates=["day"]).set_index("day")
LAB.index = pd.DatetimeIndex(LAB.index).tz_convert("UTC") if LAB.index.tz else pd.DatetimeIndex(LAB.index).tz_localize("UTC")
DAYS = LAB.index
SH = LAB["shared"]
FAST = [f"L{i}" for i in range(1, 9)]
DES = (pd.Timestamp("2020-01-01", tz="UTC"), pd.Timestamp("2021-12-31", tz="UTC"))
VAL = (pd.Timestamp("2022-01-01", tz="UTC"), bc.LAST_DAY)
SH_EPS = [("2022-01..2023-01", "2022-01-14", "2023-01-12"), ("2024-08..2024-10", "2024-08-10", "2024-10-13"),
          ("2025-11..2026-08", "2025-11-16", "2026-08-18"), ("2026-12 live", "2026-12-04", "2026-12-11")]


def bear_of(k: str) -> pd.Series:
    return LAB[k].astype(bool)


def const(v: float) -> pd.Series:
    return pd.Series(v, index=DAYS)


def policy(name: str, B: pd.Series | None = None) -> dict[str, pd.Series]:
    """Per signal day: risk % for swing long plans, swing short plans, LDS, DNS."""
    if name == "P0":
        return {"L": const(LOW), "S": const(LOW), "lds": const(1.0), "dns": const(0.25)}
    if name == "P1":
        return {"L": (~B) * LOW, "S": const(LOW), "lds": const(1.0), "dns": const(0.25)}
    if name == "P2":
        st = pd.Series(np.where(B, "bear", SH), index=DAYS)
        return {"L": (st == "mixed") * LOW, "S": (st == "bull") * LOW / 2, "lds": pd.Series(np.where(st == "bull", 1.0, 0.5), index=DAYS),
                "dns": st.isin(["bull", "bear"]) * 0.25}
    if name == "P3":
        return {"L": (~B) * LOW, "S": B * LOW, "lds": const(1.0), "dns": const(0.25)}
    if name == "P4":
        return {"L": (~B) * LOW, "S": B * LOW, "lds": pd.Series(np.where(B, 1.0, 0.5), index=DAYS), "dns": const(0.25)}
    raise ValueError(name)


def legs(P: dict, pol: dict, refill: bool = True) -> pd.DataFrame:
    """Every trade of the book with its weight (% of equity per 1R): columns leg, day, xday, w, r1, r2, filled, open_end."""
    sw = P["swing"]
    cnt = sw.groupby(["day", "side"]).size().unstack(fill_value=0).reindex(DAYS, fill_value=0)
    rl, rs = pol["L"].astype(float), pol["S"].astype(float)
    if refill:
        den = cnt["long"] * (rl > 0) + cnt["short"] * (rs > 0)
    else:
        den = cnt["long"] + cnt["short"]
    per = (N / den.replace(0, np.nan)).fillna(0.0)
    risk = np.where(sw["side"] == "long", rl.reindex(sw["day"]).to_numpy(), rs.reindex(sw["day"]).to_numpy())
    assert not np.isnan(risk).any()
    slot = per.reindex(sw["day"]).to_numpy() * (risk > 0)
    out = [pd.DataFrame({"leg": "swing_" + sw["side"], "day": sw["day"], "xday": sw["xday"], "w": slot * risk, "n": slot,
                         "r1": sw["r1"], "r2": sw["r2"], "filled": sw["filled"], "open_end": sw["open_end"]})]
    for k in ("lds", "dns"):
        x = P[k]
        w = pol[k].reindex(x["day"]).to_numpy(float)
        assert not np.isnan(w).any()
        out.append(pd.DataFrame({"leg": k, "day": x["day"], "xday": x["xday"], "w": w, "n": (w > 0).astype(float),
                                 "r1": x["r1"], "r2": x["r2"], "filled": True, "open_end": False}))
    t = pd.concat(out, ignore_index=True)
    t["p1"], t["p2"] = t["w"] * t["r1"], t["w"] * t["r2"]  # % of the demo
    return t


def dd(t: pd.DataFrame, col: str) -> float:
    s = t.groupby("xday")[col].sum().sort_index().cumsum()
    s = pd.concat([pd.Series([0.0]), s.reset_index(drop=True)])
    return float((s.cummax() - s).max())


def summ(t: pd.DataFrame, a, b) -> dict:
    x = t[(t["day"] >= a) & (t["day"] <= b)]
    f = x[x["filled"] & (x["w"] > 0)]
    out = {"pct_1x": round(float(x["p1"].sum()), 2), "pct_2x": round(float(x["p2"].sum()), 2),
           "dd_1x": round(dd(x, "p1"), 2), "dd_2x": round(dd(x, "p2"), 2)}
    for leg in ("swing", "lds", "dns"):
        y = f[f["leg"].str.startswith(leg)]
        n = float(y["n"].sum())
        out[f"{leg}_pct"] = round(float(x.loc[x["leg"].str.startswith(leg), "p1"].sum()), 2)
        out[f"{leg}_fills"] = round(n, 1)
        out[f"{leg}_meanR"] = round(float(np.average(y["r1"], weights=y["w"])), 3) if len(y) and y["w"].sum() > 0 else None
    return out


def run(P: dict, name: str, B: pd.Series | None, refill: bool = True) -> dict:
    t = legs(P, policy(name, B), refill)
    res = {"design": summ(t, *DES), "validation": summ(t, *VAL)}
    for ep, a, b in SH_EPS:
        res[ep] = summ(t, pd.Timestamp(a, tz="UTC"), pd.Timestamp(b, tz="UTC"))
    res["_t"] = t
    return res


def by_state(t: pd.DataFrame, t0: pd.DataFrame, B: pd.Series, a, b) -> dict:
    """Policy minus P0 (% of the demo, 1x / 2x) by shared state and by the fast label's state, signal days in [a, b]."""
    out = {}
    for nm, st in (("shared", SH), ("fast", pd.Series(np.where(B, "bear", "not"), index=DAYS))):
        for s in sorted(st.unique()):
            days = st.index[st == s]
            m, m0 = t["day"].isin(days) & (t["day"] >= a) & (t["day"] <= b), t0["day"].isin(days) & (t0["day"] >= a) & (t0["day"] <= b)
            out[f"{nm}:{s}"] = (round(float(t.loc[m, "p1"].sum() - t0.loc[m0, "p1"].sum()), 2),
                                round(float(t.loc[m, "p2"].sum() - t0.loc[m0, "p2"].sum()), 2), int((st.loc[a:b] == s).sum()))
    return out


def fast_episodes(B: pd.Series) -> list[tuple[str, pd.Timestamp, pd.Timestamp]]:
    """Validation runs of the label's bear, merged across gaps <= 10 days, kept >= 20 days (PREREG)."""
    b = B[B.index >= VAL[0]]
    runs, cur = [], None
    for d, v in b.items():
        if v:
            if cur and (d - cur[1]).days <= 11:
                cur[1] = d
            else:
                if cur:
                    runs.append(cur)
                cur = [d, d]
    if cur:
        runs.append(cur)
    return [(f"{a.date()}..{e.date()}", a, e) for a, e in runs if (e - a).days + 1 >= 20 or e >= bc.LAST_DAY - pd.Timedelta("7D")]


def main() -> None:
    P = pools.build()
    lag = {r["label"]: r for r in json.loads((bc.OUT / "lag.json").read_text())["labels"]}
    base = run(P, "P0", None)
    t0 = base.pop("_t")
    # ── the criterion (design only) ──
    crit = {}
    for k in ["S"] + FAST:
        r = run(P, "P1", bear_of(k))
        crit[k] = {"design_lag": lag[k]["design_mean_lag"],
                   "eligible": k != "S" and lag[k]["design_mean_lag"] < lag["S"]["design_mean_lag"],
                   "d1": round(r["design"]["pct_1x"] - base["design"]["pct_1x"], 2),
                   "d2": round(r["design"]["pct_2x"] - base["design"]["pct_2x"], 2)}
    ok = {k: v for k, v in crit.items() if v["eligible"] and v["d1"] > 0 and v["d2"] > 0}
    chosen = None
    if ok:
        best = max(v["d1"] for v in ok.values())
        tied = [k for k, v in ok.items() if best - v["d1"] <= 0.1]
        chosen = min(tied, key=lambda k: crit[k]["design_lag"])
    (bc.OUT / "choice.json").write_text(json.dumps({"criterion": crit, "chosen": chosen}, indent=1))
    print("criterion", crit, "chosen", chosen)
    F = chosen or "L1"
    BF = bear_of(F)
    pols = {"P0": ("P0", None), "P1s": ("P1", bear_of("S")), "P1f": ("P1", BF), "P2s": ("P2", bear_of("S")),
            "P2f": ("P2", BF), "P3s": ("P3", bear_of("S")), "P3f": ("P3", BF), "P4f": ("P4", BF)}
    eps = fast_episodes(BF)
    res = {}
    for nm, (p, B) in pols.items():
        r = dict(base) if nm == "P0" else run(P, p, B)
        t = t0 if nm == "P0" else r.pop("_t")
        for ep, a, b in eps:
            r[f"fast {ep}"] = summ(t, a, b)
        r["by_state_val"] = by_state(t, t0, BF, *VAL) if nm != "P0" else None
        r["by_state_design"] = by_state(t, t0, BF, *DES) if nm != "P0" else None
        if nm in ("P1f", "P3f"):
            nr = run(P, p, B, refill=False)
            nr.pop("_t")
            r["no_refill"] = {"design": nr["design"], "validation": nr["validation"]}
        res[nm] = r
    # descriptive: every label under P1 and P3 in validation (not chosen = descriptive)
    desc = {}
    for k in ["S"] + FAST:
        for p in ("P1", "P3"):
            r = run(P, p, bear_of(k))
            desc[f"{p} {k}"] = {"design_delta_1x": round(r["design"]["pct_1x"] - base["design"]["pct_1x"], 2),
                                "val_delta_1x": round(r["validation"]["pct_1x"] - base["validation"]["pct_1x"], 2),
                                "val_delta_2x": round(r["validation"]["pct_2x"] - base["validation"]["pct_2x"], 2),
                                "val_dd_1x": r["validation"]["dd_1x"]}
    (bc.OUT / "book.json").write_text(json.dumps({"chosen": chosen, "label_used": F, "fast_episodes": [(e, str(a.date()), str(b.date())) for e, a, b in eps],
                                                  "policies": res, "all_labels": desc}, indent=1, default=str))
    print("book done; fast episodes", [e for e, _, _ in eps])


if __name__ == "__main__":
    main()
