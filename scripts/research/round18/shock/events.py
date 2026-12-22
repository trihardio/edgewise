"""Shock events from closed hourly bars (definitions: PLAN.md). Position i = the hour that has just closed; act at the open of hour i+1."""
from pathlib import Path
import numpy as np
import pandas as pd
H = Path(__file__).resolve().parent
ROOT = H.parents[3]
HR = 3_600_000_000_000


def dedupe(b, gap=24):
    out, last = [], -10**9
    for i in np.flatnonzero(b):
        if i - last >= gap:
            out.append(i); last = i
    return np.array(out, int)


def fresh(b):
    """First hour of a run."""
    b = np.asarray(b, bool)
    return b & ~np.r_[False, b[:-1]]


class Mkt:
    def __init__(self, mode, cut=None):
        z = np.load(H / f"cache/h_{mode}.npz")
        n = len(z["idx"]) if cut is None else int(np.searchsorted(z["idx"], pd.Timestamp(cut).value))
        self.idx = pd.DatetimeIndex(z["idx"][:n]).tz_localize("UTC")
        self.cols = z["cols"].astype(str)
        self.o, self.h, self.l, self.c, self.q, self.tk = (z[k][:n] for k in ("open", "high", "low", "close", "quote_volume", "taker"))
        top = pd.read_parquet(H / f"cache/top_{mode}.parquet").shift(1, fill_value=False).to_numpy(bool)
        self.top = np.repeat(top, 24, 0)[:n]                                    # yesterday's list, known all day
        self.btc = int(np.flatnonzero(self.cols == "binance:BTCUSDT")[0])
        dq = np.nansum(self.q[: n // 24 * 24].reshape(-1, 24, self.q.shape[1]), 1); dq[dq == 0] = np.nan
        m = pd.DataFrame(dq).rolling(30, min_periods=15).median().shift(1).to_numpy(np.float32)
        self.med = np.repeat(m, 24, 0)
        if len(self.med) < n: self.med = np.vstack([self.med, np.repeat(self.med[-1:], n - len(self.med), 0)])
        self.mode, self.n = mode, n

    def ret(self, k):
        r = np.full_like(self.c, np.nan); r[k:] = self.c[k:] / self.c[:-k] - 1
        return r

    def basket(self, k, vw=False):
        r = np.where(self.top, self.ret(k), np.nan); r[:, self.btc] = np.nan
        w = np.where(np.isfinite(r), self.med if vw else 1.0, 0.0); w = np.nan_to_num(w)
        s = w.sum(1)
        return np.where(s > 0, (np.nan_to_num(r) * w).sum(1) / np.where(s > 0, s, 1), np.nan)

    def dom(self, k=24, vw=False):
        return self.ret(k)[:, self.btc] - self.basket(k, vw)


def oi_btc(idx):
    m = pd.read_parquet(ROOT / "data/cache/binance_vision/hourly/metrics_BTCUSDT.parquet", columns=["oi"])["oi"]
    if idx[-1] > m.index[-1]:
        x = pd.read_parquet(ROOT / "scripts/research/round15/w1_majors_micro/data/metrics_BTCUSDT.parquet", columns=["oi"])["oi"]
        m = pd.concat([m, x[x.index > m.index[-1]]])
    m = m[m.index <= idx[-1] + pd.Timedelta(hours=1)]
    # hour stamped t closes at t+1h: the last row stamped before the close (5 minutes of delay)
    return m.where(m > 0).reindex(idx + pd.Timedelta(minutes=55)).to_numpy(float)


def market(M):
    S = lambda x: pd.Series(np.asarray(x, float))  # noqa: E731
    E = {}
    for nm, vw in (("DOM", False), ("DOMv", True)):
        d = S(M.dom(24, vw)); z = d / d.rolling(2160, min_periods=720).std().shift(24)
        E[nm + "+"], E[nm + "-"] = fresh(z > 2.5), fresh(z < -2.5)
    r1 = S(M.ret(1)[:, M.btc]); v = S(M.q[:, M.btc]); vz = v / v.rolling(720, min_periods=360).median().shift(1)
    oi = S(oi_btc(M.idx)); doi = oi / oi.shift(1) - 1
    E["CASC-"], E["CASC+"] = (doi <= -.03) & (r1 <= -.02) & (vz >= 3), (doi <= -.03) & (r1 >= .02) & (vz >= 3)
    a = np.where(M.top & (M.q > 0), np.log((M.h - M.l) / M.c * 1e9 / np.where(M.q > 0, M.q, 1) + 1e-9), np.nan)
    A = pd.DataFrame(a); base = A.rolling(720, min_periods=360).median().shift(1)
    x = (A - base).median(axis=1); mad = (x - x.rolling(720, min_periods=360).median()).abs().rolling(720, min_periods=360).median().shift(1) * 1.4826
    E["LIQ"] = fresh((x - x.rolling(720, min_periods=360).median().shift(1)) / mad > 3)
    lo = pd.DataFrame(M.l).rolling(72, min_periods=72).min().shift(1).to_numpy(); hi = pd.DataFrame(M.h).rolling(72, min_periods=72).max().shift(1).to_numpy()
    n = np.maximum(M.top.sum(1), 1)
    ok = M.top.sum(1) >= 15
    E["SWEEP-"] = ok & (((M.l < lo) & (M.c > lo) & M.top).sum(1) / n >= .2)
    E["SWEEP+"] = ok & (((M.h > hi) & (M.c < hi) & M.top).sum(1) / n >= .2)
    sg = r1.rolling(720, min_periods=360).std().shift(1)
    E["VOL-"], E["VOL+"] = r1 < -5 * sg, r1 > 5 * sg
    e = pd.read_csv(ROOT / "data/results/research/crypto_round13/events.csv", parse_dates=["t_utc"])
    b = np.zeros(M.n, bool)
    p = M.idx.searchsorted(e.t_utc, side="right") - 1                           # the hour that holds the release
    b[p[(e.t_utc >= M.idx[0]) & (e.t_utc < M.idx[-1] + pd.Timedelta(hours=1))]] = True
    E["MACRO"] = b
    return {k: dedupe(np.asarray(v, bool)) for k, v in E.items()}


def coin(M):
    r = pd.DataFrame(M.ret(1)); sg = r.rolling(720, min_periods=360).std().shift(1)
    q = pd.DataFrame(M.q); vz = q / q.rolling(720, min_periods=360).median().shift(1)
    z = (r / sg).to_numpy(); r = r.to_numpy(); vz = vz.to_numpy()
    up, dn = (r >= .08) & (z >= 6) & (vz >= 10) & (M.tk > .55), (r <= -.08) & (z <= -6) & (vz >= 10) & (M.tk < .45)
    out = {}
    for k, b in (("PUMP", up), ("DUMP", dn)):
        L = [(i, j) for j in range(b.shape[1]) for i in dedupe(b[:, j])]
        out[k] = np.array(sorted(L), int).reshape(-1, 2)
    return out


if __name__ == "__main__":
    import sys
    M = Mkt("design")
    E = market(M); yr = M.idx.year
    print("oi ok", np.isfinite(oi_btc(M.idx)).mean().round(3))
    for k, i in E.items(): print(f"{k:8}{len(i):5}  " + " ".join(f"{y}:{(yr[i] == y).sum()}" for y in range(2020, 2024)))
    for k, i in coin(M).items(): print(f"{k:8}{len(i):5}  " + " ".join(f"{y}:{(yr[i[:, 0]] == y).sum()}" for y in range(2020, 2024)))
    # causality: rebuild on a cut panel, events before the cut must be the same
    for c in ("2022-05-12 06:00", "2023-03-10 13:00"):
        X = Mkt("design", pd.Timestamp(c, tz="UTC")); e2 = market(X)
        bad = [k for k in E if not np.array_equal(E[k][E[k] < X.n], e2[k])]
        c1, c2 = coin(M), coin(X); bad += [k for k in c1 if not np.array_equal(c1[k][c1[k][:, 0] < X.n], c2[k])]
        print("cut", c, "CAUSAL" if not bad else f"DIFFERS {bad}")
