"""Task 3: the 32 pre-registered versions (PREREG.md), their controls and the pass rule. Writes out/fam_*.json/md."""
from __future__ import annotations

import glob
import json

import numpy as np
import pandas as pd

import common as C
import sim

RNG = np.random.default_rng(20261211)
NDRAW = 200

# config = (side, dist key, target k or None, time stop H, exit-rule key or None)
CFG = {
    "F1a": (-1, "A", 2, 10, None), "F1a3": (-1, "A", 3, 20, None), "F1b": (-1, "B", 2, 10, None),
    "F1b3": (-1, "B", 3, 20, None),
    "F2x": (1, "C", None, 7, "sma10"), "F2t": (1, "C", 2, 10, None),
    "F3": (1, "D", 2, 10, None), "F3_3": (1, "D", 3, 20, None),
    "F4c": (-1, "E3", None, 30, "chan"), "F4t15": (-1, "E15", 2, 10, None), "F4t2": (-1, "E2", 2, 10, None),
}


def dist_of(d: pd.DataFrame, key: str) -> np.ndarray:
    c, a = d["close"], d["atr"]
    x = {"A": d["hi3"] + 0.5 * a - c, "B": d["high"] + 0.5 * a - c, "C": c - d["low"] + 0.5 * a,
         "D": c - d["lo5"] + 0.5 * a, "E3": 3 * a, "E15": 1.5 * a, "E2": 2 * a}[key]
    return x.to_numpy(float)


def xr_of(d: pd.DataFrame, key: str | None) -> np.ndarray | None:
    if key is None:
        return None
    if key == "sma10":
        return (d["close"] >= d["sma10"]).to_numpy()
    return (d["close"] > d["hi10p"]).to_numpy()  # chan


def wait_up(d: pd.DataFrame, base: np.ndarray, days: int = 3) -> np.ndarray:
    """First up close (close > prior close) within `days` bars after a base day, same segment, coin a member then."""
    up = (d["close"] > d["prevc"]).to_numpy() & d["member"].to_numpy()
    seg = d["seg"].to_numpy()
    out = np.zeros(len(d), bool)
    for t in np.flatnonzero(base):
        for u in range(t + 1, min(t + days + 1, len(d))):
            if seg[u] != seg[t]:
                break
            if up[u]:
                out[u] = True
                break
    return out


def masks(d: pd.DataFrame, q10: pd.Series) -> dict[str, np.ndarray]:
    m = d["member"].to_numpy() & (d["lab"] == "bear").to_numpy()
    c, o, rk = d["close"], d["open"], d["rank"]
    f1 = (c < d["sma50"]) & (d["sma20"] < d["sma50"])
    rej20 = (d["high"] >= d["sma20"]) & (c < d["sma20"]) & (c < o)
    rej50 = (d["high"] >= d["sma50"]) & (c < d["sma50"]) & (c < o)
    bounce = (c >= 1.15 * d["minc5p"]) & (c < o)
    t3, t7 = d["b_r3"] <= -0.10, d["b_r7"] <= -0.15
    fl = d["r7"] <= -0.20
    f3, up, uph = d["f3"], c > d["prevc"], c > d["prevh"]
    br20, br55 = (c < d["low20p"]) & (c < d["sma50"]), (c < d["low55p"]) & (c < d["sma50"])
    v = {
        "F1.1": f1 & rej20 & (rk <= 100), "F1.2": f1 & rej50, "F1.3": f1 & rej20, "F1.4": f1 & rej20 & (rk <= 30),
        "F1.5": f1 & rej20 & (d["r30"] < d["b_r30"]), "F1.6": f1 & rej20 & (f3 > 0),
        "F1.7": f1 & bounce, "F1.8": f1 & bounce,
        "F2.1": t3 & (rk <= 10), "F2.2": t3 & (rk <= 30) & fl, "F2.3": t7 & (rk <= 10), "F2.4": t7 & (rk <= 30) & fl,
        "F2.6": t3 & (rk <= 30) & fl, "F2.7": t3 & (rk <= 100) & fl,
        "F3.1": (f3 < -0.0003) & up, "F3.2": (f3 < -0.0005) & up,
        "F3.3": (f3 <= d.index.map(q10).to_series(index=d.index)) & up, "F3.4": (f3 < -0.0003) & uph,
        "F3.5": (f3 < -0.0003) & up, "F3.6": f3 < -0.0003,
        "F4.1": br20 & (rk <= 10), "F4.2": br20 & (rk <= 5), "F4.3": br55 & (rk <= 10), "F4.4": br20 & (rk <= 10),
        "F4.5": br20 & (rk <= 10), "F4.6": br20 & (rk <= 10) & (d["b_close"] < d["b_low20p"]),
    }
    out = {k: (x.fillna(False).to_numpy(bool) & m) for k, x in v.items()}
    out["F2.5"] = wait_up(d, (t3 & (rk <= 30) & fl).fillna(False).to_numpy(bool) & m)
    out["F2.8"] = wait_up(d, (t3 & (rk <= 10) & fl).fillna(False).to_numpy(bool) & m)
    return out


VCFG = {**{f"F1.{i}": "F1a" for i in (1, 2, 4, 5, 6)}, "F1.3": "F1a3", "F1.7": "F1b", "F1.8": "F1b3",
        **{f"F2.{i}": "F2x" for i in (1, 2, 3, 4, 5, 7, 8)}, "F2.6": "F2t",
        **{f"F3.{i}": "F3" for i in (1, 2, 3, 4, 6)}, "F3.5": "F3_3",
        **{f"F4.{i}": "F4c" for i in (1, 2, 3, 6)}, "F4.4": "F4t15", "F4.5": "F4t2"}
assert len(VCFG) == 28


def prepare():
    coins = sim.build()
    btc = sim.btc_frame(coins)
    # F3.3: the day's 10th percentile of f3 over member coins with funding (>= 20 coins)
    rows = []
    for sym, v in coins.items():
        d = v["d"]
        s = d.loc[d["member"] & d["f3"].notna(), "f3"]
        rows.append(s)
    allf = pd.concat(rows)
    g = allf.groupby(level=0)
    q10 = g.quantile(0.10)[g.size() >= 20]
    R = {k: {} for k in CFG}
    SIG = {}
    for sym, v in coins.items():
        d = v["d"].join(btc, how="left")
        d["lab"] = d["lab"].fillna("none")
        v["d"] = d
        for k, (side, dk, kk, H, xk) in CFG.items():
            dist = dist_of(d, dk)
            r1, x1 = sim.walk_all(d, v["fund"], v["slip"], side, dist, kk, H, xr_of(d, xk))
            r2, _ = sim.walk_all(d, v["fund"], v["slip"], side, dist, kk, H, xr_of(d, xk), mult=2.0)
            R[k][sym] = (r1, x1, r2, dist / (d["open"].shift(-1).to_numpy(float)))
        SIG[sym] = masks(d, q10)
    return coins, R, SIG


def trades_of(coins, R, SIG, ver: str) -> pd.DataFrame:
    cfg = VCFG[ver]
    out = []
    for sym, v in coins.items():
        sig = SIG[sym][ver]
        if not sig.any():
            continue
        r1, x1, r2, sp = R[cfg][sym]
        d = v["d"]
        last = -1
        for t in np.flatnonzero(sig):
            if not np.isfinite(r1[t]) or t + 1 <= last:
                continue
            last = x1[t]
            out.append((sym, d.index[t], t, r1[t], r2[t], d.index[x1[t]], sp[t], d["rank"].iat[t], d["lab"].iat[t]))
    t = pd.DataFrame(out, columns=["coin", "day", "t", "r", "r2", "exit_day", "stop_pct", "rank", "lab"])
    if len(t):
        t["split"] = C.split_of(t["day"])
        t["ep"] = C.episode_of(t["day"])
    return t


def pools(coins, R, cfg: str):
    """Per (coin, split) bear member days with a usable R, and per day the coins, for the two controls."""
    rows = []
    for sym, v in coins.items():
        d = v["d"]
        r1 = R[cfg][sym][0]
        ok = d["member"].to_numpy() & (d["lab"] == "bear").to_numpy() & np.isfinite(r1)
        if ok.any():
            rows.append(pd.DataFrame({"coin": sym, "day": d.index[ok], "r": r1[ok]}))
    p = pd.DataFrame() if not rows else pd.concat(rows, ignore_index=True)
    p["split"] = C.split_of(p["day"])
    by_cs = {k: g["r"].to_numpy() for k, g in p.groupby(["coin", "split"])}
    by_day = {k: (g["coin"].to_numpy(), g["r"].to_numpy()) for k, g in p.groupby("day")}
    return by_cs, by_day


def controls(t: pd.DataFrame, pool) -> dict:
    by_cs, by_day = pool
    a_means, b_means = [], []
    a_src = [by_cs.get((c, s)) for c, s in zip(t["coin"], t["split"])]
    b_src = []
    for c, day in zip(t["coin"], t["day"]):
        cs, rs = by_day.get(day, (np.array([]), np.array([])))
        b_src.append(rs[cs != c])
    for _ in range(NDRAW):
        a = [src[RNG.integers(len(src))] for src in a_src if src is not None and len(src)]
        b = [src[RNG.integers(len(src))] for src in b_src if len(src)]
        a_means.append(np.mean(a) if a else np.nan)
        b_means.append(np.mean(b) if b else np.nan)
    real = t["r"].mean()
    a_means, b_means = np.array(a_means), np.array(b_means)
    return {"a_mean": round(float(np.nanmean(a_means)), 3), "a_p95": round(float(np.nanpercentile(a_means, 95)), 3),
            "a_pct": round(float((a_means < real).mean()) * 100, 1), "a_beat": bool(real > np.nanpercentile(a_means, 95)),
            "b_mean": round(float(np.nanmean(b_means)), 3) if np.isfinite(b_means).any() else None,
            "b_p95": round(float(np.nanpercentile(b_means, 95)), 3) if np.isfinite(b_means).any() else None,
            "b_pct": round(float((b_means < real).mean()) * 100, 1),
            "b_beat": bool(np.isfinite(b_means).any() and real > np.nanpercentile(b_means, 95))}


def demo_dd(t: pd.DataFrame, risk: float) -> dict:
    """Demo account: each trade risks min(risk, 20% notional cap * stop %) of the start equity, booked at exit."""
    if not len(t):
        return {}
    eff = np.minimum(risk, 0.20 * t["stop_pct"].clip(lower=0).fillna(0).to_numpy())
    pnl = pd.Series(eff * t["r"].to_numpy(), index=t["exit_day"]).sort_index()
    eq = 1 + pnl.cumsum()
    dd = (eq / eq.cummax() - 1).min()
    return {"ret_pct": round(float(eq.iloc[-1] - 1) * 100, 1), "max_dd_pct": round(float(min(dd, 0)) * 100, 1)}


def judge(t: pd.DataFrame, pool, ver: str) -> dict:
    res = {"version": ver, "cfg": CFG[VCFG[ver]] if ver in VCFG else None}
    for sp in ("design", "validation"):
        x = t[t["split"] == sp] if len(t) else t
        c = C.cell(x)
        if c.get("n", 0):
            yrs = (x["day"].max() - x["day"].min()).days / 365.25 or 1
            c["per_year"] = round(len(x) / max(yrs, 0.25), 1)
            c["ctrl"] = controls(x, pool) if pool is not None else None
            c["eps"] = {e: [int(len(g)), round(float(g["r"].mean()), 3)] for e, g in x.groupby("ep") if e}
            c["demo1"], c["demo025"] = demo_dd(x, 0.01), demo_dd(x, 0.0025)
        res[sp] = c
    d, v = res["design"], res["validation"]
    dz = d.get("n", 0) >= 30 or d.get("days", 0) >= 20
    res["design_pass"] = bool(dz and d["mean"] > 0 and d["b5"] > 0 and d["pf"] >= 1.2 and d["mean2"] > 0 and
                              d["ctrl"]["a_beat"] and d["ctrl"]["b_beat"]) if d.get("n", 0) else False
    if v.get("n", 0):
        eps = [m for n, m in v["eps"].values()]
        res["val_items"] = {"count": v["n"] >= 30 or v["days"] >= 20, "mean": v["mean"] > 0, "x2": v["mean2"] > 0,
                            "pf": v["pf"] >= 1.1, "ex3c10d": (v.get("ex3c10d") or -1) > 0, "ctrl_a": v["ctrl"]["a_beat"],
                            "episodes": sum(m > 0 for m in eps) >= len(eps) / 2 if eps else False}
        res["val_pass"] = all(res["val_items"].values())
    return res


def main() -> None:
    coins, R, SIG = prepare()
    allres, alltr = {}, {}
    pool_cache = {}
    for ver in sorted(VCFG, key=lambda s: (s[:2], int(s.split(".")[1]))):
        t = trades_of(coins, R, SIG, ver)
        cfg = VCFG[ver]
        if cfg not in pool_cache:
            pool_cache[cfg] = pools(coins, R, cfg)
        allres[ver] = judge(t, pool_cache[cfg], ver)
        alltr[ver] = t
        d, v = allres[ver]["design"], allres[ver].get("validation", {})
        print(ver, "design", C.fmt(d) if d.get("n") else 0, "| val", C.fmt(v) if v.get("n") else 0, flush=True)
    pd.concat([t.assign(version=k) for k, t in alltr.items() if len(t)]).to_parquet(C.OUT / "fam_trades.parquet")
    C.dump("fam_results.json", allres)


if __name__ == "__main__":
    main()
