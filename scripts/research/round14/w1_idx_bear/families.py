"""Round 14 W1 task 3: the simulator families F1 CAP, F2 THR, F4 FX, F5 DIV (PREREG.md), their controls, the pass
rule, and the bull / mixed cells (descriptive). F3 RSL runs through the engine in rsl.py.

  .venv/bin/python scripts/research/round14/w1_idx_bear/families.py [--draws 50]
Writes out/fam_trades.parquet (every rule trade, every regime, 1x and 2x) and out/fam_results.json.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402

REG = C.regimes()
DATES = REG.index
EXPORTERS = {"Thermal Coal", "Coking Coal", "Gold", "Other Precious Metals & Mining", "Other Industrial Metals & Mining",
             "Copper", "Aluminum", "Silver", "Oil & Gas E&P", "Paper & Paper Products"}

# version: (family, params)
VERSIONS = {
    "CAP-B25-H10": ("CAP", {"B": 0.25, "H": 10}), "CAP-B25-H20": ("CAP", {"B": 0.25, "H": 20}),
    "CAP-B30-H10": ("CAP", {"B": 0.30, "H": 10}), "CAP-B30-H20": ("CAP", {"B": 0.30, "H": 20}),
    "THR-H20": ("THR", {"H": 20}), "THR-H40": ("THR", {"H": 40}),
    "FX-T1-H10": ("FX", {"T": 1, "H": 10}), "FX-T1-H20": ("FX", {"T": 1, "H": 20}),
    "FX-T2-H10": ("FX", {"T": 2, "H": 10}), "FX-T2-H20": ("FX", {"T": 2, "H": 20}),
    "DIV-Y": ("DIV", {"H": 20, "beta": False}), "DIV-YB": ("DIV", {"H": 20, "beta": True}),
}


# ── index-level series ───────────────────────────────────────────────────────
def fx_series() -> pd.Series:
    e = pd.read_csv(C.CACHE / "ecb.csv", parse_dates=["day"]).set_index("day")["usdidr"]
    return e.reindex(DATES.union(e.index)).ffill().reindex(DATES)  # last ECB rate dated on or before the session


def cooldown(mask: pd.Series, n: int) -> list[pd.Timestamp]:
    out, last = [], -10**9
    for i, v in enumerate(mask.to_numpy()):
        if v and i - last > n:
            out.append(i)
            last = i
    return [DATES[i] for i in out]


def triggers(fam: str, p: dict, regime: str) -> list[pd.Timestamp]:
    lab, b, c = REG["regime"] == regime, REG["breadth50"], REG["close"]
    if fam == "CAP":
        return cooldown(lab & (b <= p["B"]) & (c > c.shift(1)), 10)
    if fam == "THR":
        return cooldown(lab & (b >= 0.40) & (b - b.shift(1).rolling(10).min() >= 0.25), 20)
    if fam == "FX":
        fx = fx_series()
        m = (fx / fx.shift(20) - 1 >= 0.02) if p["T"] == 1 else (fx >= fx.rolling(60).max())
        return cooldown(lab & m.fillna(False), 10)
    if fam == "DIV":
        pos = pd.Series(np.arange(len(DATES)) % 20 == 0, index=DATES)
        return list(DATES[(lab & pos).to_numpy()])
    raise ValueError(fam)


def data_days(fam: str) -> pd.Series:
    """Sessions where the family's trigger data exist (the pool for the random-day control)."""
    if fam in ("CAP", "THR"):
        return REG["breadth50"].notna()
    if fam == "FX":
        return fx_series().notna() & fx_series().shift(60).notna()
    return pd.Series(True, index=DATES)


# ── stocks, yields, betas ────────────────────────────────────────────────────
def load_stocks() -> dict[str, C.Stock]:
    return {s: C.build_stock(s, d) for s, d in C.panel().items()}


def bar_at(S: C.Stock, day: pd.Timestamp) -> int | None:
    dn = C.dnum(day)
    i = int(np.searchsorted(S.day, dn))
    return i if i < len(S.day) and S.day[i] == dn else None


def yields() -> dict[str, pd.Series]:
    """Trailing-12-month dividend yield per stock per session: dividends with ex-date in (t - 365 days, t] over the
    not-dividend-adjusted close of t (Yahoo, auto_adjust=False)."""
    dv = pd.read_parquet(C.CACHE / "divs.parquet")
    out = {}
    for s, g in dv.groupby("sym"):
        g = g.drop_duplicates("day").set_index("day").sort_index()
        div = g["dividend"].fillna(0.0)
        ttm = div.rolling("365D").sum()
        out[s] = (ttm / g["close_raw"]).where(g["close_raw"] > 0)
    return out


def betas() -> dict[str, pd.Series]:
    ri = REG["close"].pct_change()
    out = {}
    for s, d in C.panel().items():
        r = d["close"].pct_change().reindex(DATES)
        cov = r.rolling(120, min_periods=100).cov(ri)
        out[s] = cov / ri.rolling(120, min_periods=100).var()
    return out


# ── baskets ──────────────────────────────────────────────────────────────────
class Book:
    def __init__(self, stocks, meta, yld, beta):
        self.S, self.meta, self.yld, self.beta = stocks, meta, yld, beta

    def eligible(self, day: pd.Timestamp) -> list[tuple[str, int, float]]:
        out = []
        for s, S in self.S.items():
            i = bar_at(S, day)
            if i is not None and S.elig[i]:
                out.append((s, i, float(S.val20[i])))
        return out

    def basket(self, fam: str, p: dict, day: pd.Timestamp, elig=None) -> list[tuple[str, int]]:
        el = elig if elig is not None else self.eligible(day)
        if fam in ("CAP", "THR"):
            return [(s, i) for s, i, _ in sorted(el, key=lambda x: -x[2])[:20]]
        if fam == "FX":
            ex = [x for x in el if self.meta.get(x[0], {}).get("industry") in EXPORTERS]
            return [(s, i) for s, i, _ in sorted(ex, key=lambda x: -x[2])[:10]]
        if fam == "DIV":
            cand = []
            for s, i, _ in el:
                y = self.yld.get(s)
                yv = y.asof(day) if y is not None and len(y) and y.index[0] <= day else np.nan
                if not np.isfinite(yv) or yv < 0.04:
                    continue
                if p["beta"]:
                    bv = self.beta[s].get(day, np.nan)
                    if not (np.isfinite(bv) and bv < 0.8):
                        continue
                cand.append((s, i, yv))
            return [(s, i) for s, i, _ in sorted(cand, key=lambda x: -x[2])[:10]]
        raise ValueError(fam)


def run_days(book: Book, picks: dict[pd.Timestamp, list[tuple[str, int]]], H: int, ks=(1.0,)) -> list[dict]:
    """Simulate every (day, stock) pick in time order; a stock still held in this run is skipped."""
    rows, busy = [], {}
    for day in sorted(picks):
        for s, i in picks[day]:
            if busy.get(s, -1) >= C.dnum(day) + 1:
                continue
            S = book.S[s]
            f = C.simulate(S, i, hold=H, k=ks[0])
            if not f.ok:
                continue
            busy[s] = f.exit_day
            row = {"sym": s, "sig_day": day, "entry_day": C.dstr(f.entry_day), "exit_day": C.dstr(f.exit_day),
                   "entry": f.entry, "stop": f.stop, "r": f.r, "pct": f.pct, "reason": f.reason}
            for k in ks[1:]:
                f2 = C.simulate(S, i, hold=H, k=k)
                row[f"r_{k:g}x"], row[f"pct_{k:g}x"] = f2.r, f2.pct
            rows.append(row)
    return rows


def mean_r(rows: list[dict]) -> float:
    return float(np.mean([r["r"] for r in rows])) if rows else float("nan")


# ── one version ──────────────────────────────────────────────────────────────
def per_episode(df: pd.DataFrame) -> dict:
    return {e: {"trades": len(g), "days": int(g["sig_day"].nunique()), "mean_r": round(float(g["r"].mean()), 3)}
            for e, g in df.groupby(df["sig_day"].map(C.episode_of))}


def judge(v: dict) -> dict:
    """PREREG pass rule on v['design'] / v['validation'] summaries and controls."""
    D, V = v["design"], v["validation"]
    why = []
    if D.get("trades", 0) < 30 or D.get("days", 0) < 8:
        why.append("design count")
    if not D.get("trades"):
        return {"pass": False, "fails": why + ["no design trades"]}
    if not (D["mean_r"] > 0 and D["boot_p5"] > 0):
        why.append("design mean/p5")
    if D["pf"] < 1.2:
        why.append("design PF")
    if not D.get("mean_r_2x", -1) > 0:
        why.append("design 2x")
    if not (D["mean_r"] > v["ctrl"]["design"]["a"] and D["mean_r"] > v["ctrl"]["design"]["b"]):
        why.append("design controls")
    if V.get("trades", 0) < 30 or V.get("days", 0) < 8:
        why.append("validation count")
    if V.get("trades"):
        if not V["mean_r"] > 0:
            why.append("validation mean")
        if not V.get("mean_r_2x", -1) > 0:
            why.append("validation 2x")
        if V["pf"] < 1.1:
            why.append("validation PF")
        if not V["wo_best5"] > 0:
            why.append("validation w/o best 5%")
        if not V["mean_r"] > v["ctrl"]["validation"]["a"]:
            why.append("validation control a")
        eps = [e for k, e in v["episodes"].items() if k != "other" and k >= "2018"]
        if not eps or sum(e["mean_r"] > 0 for e in eps) < len(eps) / 2:
            why.append("validation episodes")
    else:
        why.append("no validation trades")
    return {"pass": not why, "fails": why}


def run_version(book: Book, name: str, fam: str, p: dict, draws: int, rng: np.random.Generator) -> tuple[dict, pd.DataFrame]:
    H = p["H"]
    res, frames = {"family": fam, "params": p}, []
    for regime in ("bear", "bull", "mixed"):
        days = triggers(fam, p, regime)
        picks = {d: book.basket(fam, p, d) for d in days}
        rows = run_days(book, picks, H, ks=(1.0, 2.0))
        df = pd.DataFrame(rows)
        if df.empty:
            res[regime] = {"design": {"trades": 0}, "validation": {"trades": 0}}
            continue
        df["version"], df["regime"] = name, regime
        df["period"] = np.where(df["sig_day"] < C.SPLIT, "design", "validation")
        df["day_key"] = df["sig_day"]
        frames.append(df)
        cell = {}
        for per in ("design", "validation"):
            x = df[df["period"] == per]
            cell[per] = C.summary(x, None, x["r_2x"] if len(x) else None)
            cell[per]["event_days"] = sum((d < C.SPLIT) == (per == "design") for d in days)
        res[regime] = cell
        if regime != "bear":
            continue
        cell["episodes"] = per_episode(df)
        # controls (PREREG): (a) random in-regime days, same basket rule; (b) same days, random stocks outside the basket
        pool = REG.index[(REG["regime"] == "bear") & data_days(fam)]
        ctrl = {}
        for per in ("design", "validation"):
            ev = [d for d in days if (d < C.SPLIT) == (per == "design")]
            pp = [d for d in pool if (d < C.SPLIT) == (per == "design")]
            if not ev:
                ctrl[per] = {"a": float("nan"), "b": float("nan")}
                continue
            a_m, b_m = [], []
            eligs = {d: book.eligible(d) for d in ev}
            for _ in range(draws):
                if fam == "DIV":  # (a) the 10 most liquid eligible stocks on the same days: deterministic, one run
                    if not a_m:
                        pa = {d: [(s, i) for s, i, _ in sorted(eligs[d], key=lambda x: -x[2])[:10]] for d in ev}
                        a_m.append(mean_r(run_days(book, pa, H)))
                else:
                    rd = sorted(rng.choice(np.array(pp, dtype="datetime64[ns]"), size=min(len(ev), len(pp)),
                                           replace=False))
                    pa = {pd.Timestamp(d): book.basket(fam, p, pd.Timestamp(d)) for d in rd}
                    a_m.append(mean_r(run_days(book, pa, H)))
                pb = {}
                for d in ev:
                    taken = {s for s, _ in picks[d]}
                    rest = [(s, i) for s, i, _ in eligs[d] if s not in taken]
                    n = len(picks[d])
                    if rest and n:
                        sel = rng.choice(len(rest), size=min(n, len(rest)), replace=False)
                        pb[d] = [rest[j] for j in sel]
                b_m.append(mean_r(run_days(book, pb, H)))
            ctrl[per] = {"a": round(float(np.nanmean(a_m)), 4), "b": round(float(np.nanmean(b_m)), 4),
                         "a_p95": round(float(np.nanpercentile(a_m, 95)), 4) if len(a_m) > 1 else None}
        res["ctrl"] = ctrl
        res["verdict"] = judge({"design": cell["design"], "validation": cell["validation"], "ctrl": ctrl,
                                "episodes": cell["episodes"]})
    return res, (pd.concat(frames, ignore_index=True) if frames else pd.DataFrame())


def main(draws: int) -> None:
    t0 = time.time()
    stocks = load_stocks()
    meta = json.loads((C.CACHE / "meta.json").read_text())
    book = Book(stocks, meta, yields(), betas())
    print(f"loaded {len(stocks)} stocks in {time.time() - t0:.0f}s", flush=True)
    rng = np.random.default_rng(14)
    out, frames = {}, []
    for name, (fam, p) in VERSIONS.items():
        r, df = run_version(book, name, fam, p, draws, rng)
        out[name] = r
        frames.append(df)
        b = r.get("bear", {})
        print(name, "design", b.get("design", {}).get("trades"), b.get("design", {}).get("mean_r"),
              "valid", b.get("validation", {}).get("trades"), b.get("validation", {}).get("mean_r"),
              r.get("verdict", {}).get("pass"), f"{time.time() - t0:.0f}s", flush=True)
    C.OUT.mkdir(exist_ok=True)
    pd.concat(frames, ignore_index=True).to_parquet(C.OUT / "fam_trades.parquet", index=False)
    (C.OUT / "fam_results.json").write_text(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--draws", type=int, default=50)
    main(ap.parse_args().draws)
