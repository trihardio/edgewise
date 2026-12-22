"""F4: forecast-band breach (vol surprise) on 15m decisions, BTC/ETH/SOL perp 1m bars.

At every 15m decision D (bars < D closed, g = D-1 the last closed 1m bar): the move of the last hour
m = ln c[g] - ln c[g-60] is compared with the 90% band issued an hour earlier, q = ln(5) x s[g-60], where s is a
Laplace scale for the next-hour |log move| from log mean |1h return| over the last 1, 6, 24, 168 hours plus
hour-of-day sin/cos (crypto_hourly_study.fit_scale objective), fitted on design decisions only. Breach up: m > q.
Trades are walked by the round 15 W1 walker (reconciled to the official engine via round 13), 1 bar latency.
Usage: f4.py [--val]   (validation is read only for finalists)
"""
from __future__ import annotations

import sys
import warnings
from multiprocessing import Pool

import numpy as np
import pandas as pd

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "round15" / "w1_majors_micro"))
import lib as w1  # noqa: E402  round 15 W1 walker
from scipy.optimize import minimize  # noqa: E402

from f1lib import COINS, DESIGN_END, HERE, Coin, stats  # noqa: E402

warnings.filterwarnings("ignore")
OUT = HERE / "out" / "f4"
OUT.mkdir(parents=True, exist_ok=True)
TICK = {"BTCUSDT": 0.1, "ETHUSDT": 0.01, "SOLUSDT": 0.001}


def fit_scale(x: np.ndarray, size: np.ndarray) -> np.ndarray:
    """Copied unchanged from scripts/research/crypto_hourly_study.py (its module imports the app at import time)."""
    xb = np.c_[x, np.ones(len(x))]

    def loss(w: np.ndarray) -> tuple[float, np.ndarray]:
        z = xb @ w
        e = size * np.exp(-z)
        return float(np.mean(z + e)) + 5e-5 * float(w[:-1] @ w[:-1]), xb.T @ (1 - e) / len(z) + 1e-4 * np.r_[w[:-1], 0]

    w0 = np.zeros(xb.shape[1])
    w0[-1] = np.log(size.mean())
    return minimize(loss, w0, jac=True, method="L-BFGS-B", options={"maxiter": 500}).x


class Adapter:
    """What lib.walk needs: t (absolute minutes), o, h, l, tick, idx(), funding_sum()."""

    def __init__(self, cn: Coin):
        m0 = int(cn.t0.value // w1.NS_MIN)
        self.t = m0 + np.arange(len(cn.o), dtype="int64")
        self.o, self.h, self.l = cn.o, cn.h, cn.l
        self.tick, self.sym, self.m0 = TICK[cn.sym], cn.sym, m0
        self.f_g, self.f_v = cn.f_g + m0, cn.f_v

    def idx(self, minute: int, max_late: int = 5) -> int:
        i = minute - self.m0
        return i if 0 <= i < len(self.t) else -1

    def funding_sum(self, m0: int, m1: int) -> float:
        k = (self.f_g > m0) & (self.f_g <= m1)
        return float(self.f_v[k].sum())


def signals(cn: Coin, w: np.ndarray | None = None) -> pd.DataFrame:
    """w: fixed scale weights (phase 2); None = fit on this coin's design decisions."""
    lc = np.log(cn.c)
    n = len(lc)
    g = np.arange(14, n, 15)                      # last closed bar of each 15m decision
    r1 = np.full(n, np.nan)
    r1[60:] = np.abs(lc[60:] - lc[:-60])
    s = pd.Series(r1[g])
    f1 = s
    f6 = s.rolling(24, min_periods=24).mean()       # 6 hours of 15m-spaced 1h moves
    f24 = s.rolling(96, min_periods=96).mean()
    f168 = s.rolling(672, min_periods=672).mean()
    hr = ((g + 1) % 1440) / 1440.0 * 2 * np.pi
    X = np.c_[np.log(np.r_[[f1, f6, f24, f168]].T + 1e-6), np.sin(hr), np.cos(hr)]
    y = np.full(len(g), np.nan)
    ok = g + 60 < n
    y[ok] = np.abs(lc[g[ok] + 60] - lc[g[ok]])
    time = cn.t0 + pd.to_timedelta(g + 1, unit="min")
    fitm = (time + pd.Timedelta(hours=1) < DESIGN_END) & ~np.isnan(X).any(1) & ~np.isnan(y) & (y > 0)
    if w is None:
        w = fit_scale(X[fitm], y[fitm])
    sc = np.exp(np.c_[X, np.ones(len(X))] @ w)
    df = pd.DataFrame({"g": g, "time": time, "scale": sc})
    df["q"] = np.log(5) * df["scale"].shift(4)            # band issued one hour (4 decisions) earlier
    df["m"] = np.r_[np.full(4, np.nan), lc[g[4:]] - lc[g[4:] - 60]]
    df["issue"] = np.r_[np.full(4, np.nan), cn.c[g[4:] - 60]]
    df["px"] = cn.c[g]
    df["up"], df["dn"] = df.m > df.q, df.m < -df.q
    # coverage check on design: share of hours inside the 10-90 band (should be near 80%)
    den = (df.q.notna() & (df.time < DESIGN_END)).sum()
    cov = float(((df.m.abs() <= df.q) & (df.time < DESIGN_END)).sum() / den) if den else float("nan")
    df.attrs["cov"], df.attrs["w"] = cov, w.round(3).tolist()
    df["regime"] = cn.reg[np.minimum(g // 1440, cn.ndays - 1)]
    df["fast"] = cn.fast[np.minimum(g // 1440, cn.ndays - 1)]
    return df


VERS = {"V41": "cont", "V42": "cont_time", "V43": "fade", "V44": "cont_limit"}


def plan(df: pd.DataFrame, v: str, m0: int) -> pd.DataFrame:
    e = df[(df.up | df.dn) & df.q.notna()].copy()
    e["side"] = np.where(e.up, 1, -1)
    if v == "V43":
        e["side"] = -e["side"]
    e["D"] = m0 + e["g"] + 1
    dist = (e.px / e.issue - 1).abs()                     # move since the issue = distance to the centre
    if v in ("V41", "V42"):
        e["etype"], e["px_l"], e["valid"], e["S"] = "mkt", 0.0, 0, dist
        e["tR"] = 2.0 if v == "V41" else 1e6
    elif v == "V43":
        half = np.exp(e.q) - 1
        e["etype"], e["px_l"], e["valid"], e["S"], e["tR"] = "mkt", 0.0, 0, half, dist / half
    else:
        edge = e.issue * np.exp(np.where(e.side == 1, e.q, -e.q))
        e["etype"], e["px_l"], e["valid"], e["tR"] = "lim", edge, 60, 2.0
        e["S"] = (edge / e.issue - 1).abs()
    e["hold"], e["be"] = 240, False
    return e


def run_v(b: Adapter, e: pd.DataFrame, k: float) -> pd.DataFrame:
    rows, busy = [], -1
    for r in e.itertuples(index=False):
        if r.D < busy:
            continue
        w = w1.walk(b, int(r.D), int(r.side), r.etype, float(r.px_l), int(r.valid), float(r.S), float(r.tR),
                    int(r.hold), False, k)
        if w is None:
            continue
        busy = (w["exit_min"] + 1) if w["filled"] else (int(r.D) + w1.LAT + int(r.valid))
        w.update(sym=b.sym, regime=r.regime, fast=r.fast, q=r.q)
        rows.append(w)
    t = pd.DataFrame(rows)
    t["time"] = pd.to_datetime(t["D"].to_numpy() * w1.NS_MIN, utc=True)
    return t


def job(sym: str):
    cn = Coin(sym)
    b = Adapter(cn)
    df = signals(cn)
    res = {"cov": df.attrs["cov"], "w": df.attrs["w"], "nsig": int((df.up | df.dn).sum())}
    for v in VERS:
        e = plan(df, v, b.m0)
        for k in (1.0, 2.0):
            res[(v, k)] = run_v(b, e, k)
    return sym, res


def main(val: bool) -> None:
    with Pool(3) as p:
        parts = dict(p.map(job, COINS))
    for s, r in parts.items():
        print(s, "design band coverage", round(r["cov"], 3), "signals", r["nsig"], "w", r["w"])
    rows = []
    for v in VERS:
        for k in (1.0, 2.0):
            t = pd.concat([parts[s][(v, k)] for s in COINS], ignore_index=True)
            t.to_parquet(OUT / f"{v}_k{int(k)}.parquet")
            f = t[t["filled"]]
            for per, sub in [("design", f[f.time < DESIGN_END])] + ([("validation", f[f.time >= DESIGN_END])] if val else []):
                st = stats(sub.assign(net=sub["net"], gross=sub["gross"]))
                st.update(version=v, k=k, period=per, fill=len(sub) / max(len(t[(t.time < DESIGN_END) == (per == "design")]), 1))
                rows.append(st)
    df = pd.DataFrame(rows)
    df.to_csv(HERE / "out" / ("f4_val.csv" if val else "f4_round1.csv"), index=False)
    d = df[df.period == "design"]
    piv = d.pivot_table(index="version", columns="k", values="meanR")
    show = d[d.k == 1.0].set_index("version")[["n", "days", "fill", "win", "be_win", "pf", "gross_pct", "net_pct",
                                               "medS_pct", "boot5"]]
    show["meanR_1x"], show["meanR_2x"] = piv[1.0], piv[2.0]
    print(show.round(3).to_string())


if __name__ == "__main__":
    main("--val" in sys.argv)
