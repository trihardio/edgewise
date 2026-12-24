"""Calm coins lab: daily panels, signals, and a book that holds its positions as they were traded.

Row t trades at 00:00 UTC (the open of day t) on facts of the days up to t-1. Between rebalances nothing is resized unless a stop or a trim
does it, and each of those pays. Returns are open to open; a coin that stops trading leaves at its last close.
"""
import csv
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
ROOT = R.parents[1]
R17 = R / "round17/data"
STABLE = {"USDC", "FDUSD", "TUSD", "BUSD", "DAI", "USDP", "USDD", "USD1", "USDE", "EUR", "PAX", "USDS", "SUSD", "UST", "USTC", "AEUR", "XUSD",
          "BFUSD", "GBP", "AUD", "USDSB", "BKRW", "EURI", "PAXG", "XAUT", "BTTC", "WBTC", "WBETH", "BNSOL", "U", "RLUSD", "PYUSD", "TRY", "NGN", "RUB",
          "BIDR", "IDRT", "UAH", "BVND", "USDTC", "RENBTC", "BTCB", "BETH", "STETH", "TUSDB", "USDY", "KAG", "KAU"}


class Panel:
    """o h l c qv fp (days x coins), meme and side cost per coin."""

    def __init__(self, d, meme, major, slip=1e-3, fee=5e-4, k=1.0):
        self.idx, self.cols = d["close"].index, list(d["close"].columns)
        a = {k_: d[k_].reindex(columns=self.cols).to_numpy(np.float64).copy() for k_ in ("open", "high", "close", "qv")}
        # a dead coin's frozen tail: cut after the last day with volume
        dead = ~(a["qv"] > 0)
        tail = np.flip(np.cumprod(np.flip(dead, 0), 0), 0).astype(bool)
        for v in a.values():
            v[tail] = np.nan
        cf = pd.DataFrame(a["close"]).ffill().to_numpy()       # a halt inside its life: the price stands still
        hole = np.isnan(a["close"]) & ~np.isnan(cf) & ~tail
        for k_ in ("open", "high", "close"):
            a[k_][hole] = cf[hole]
        self.o, self.h, self.c, self.qv = a["open"], a["high"], a["close"], a["qv"]
        self.fp = np.nan_to_num(d["fp"].groupby(level=0).sum(min_count=1).reindex(index=self.idx, columns=self.cols).to_numpy(np.float64)) if "fp" in d else np.zeros(self.c.shape)
        self.meme, self.major = np.array(meme), np.array(major)
        self.side = k * (fee + np.where(self.major, 2e-4, np.where(self.meme, 1e-2, slip)))
        nxt = np.vstack([self.o[1:], np.full((1, len(self.cols)), np.nan)])
        self.ret = np.where(np.isnan(nxt), self.c / self.o - 1, nxt / self.o - 1)
        C = pd.DataFrame(self.c)
        self.lr = np.log(C).diff().to_numpy()
        self.med = pd.DataFrame(self.qv).rolling(30, min_periods=20).median().to_numpy()
        self.age = np.where(np.isnan(self.c), np.nan, np.cumsum(~np.isnan(self.c), 0))
        self.btc = next(i for i, s in enumerate(self.cols) if s in ("BTCUSDT", "BTC"))

    def uni(self, top, min_qv=2e6, age=60):
        m = np.where((self.med >= min_qv) & (self.age >= age), self.med, np.nan)
        return pd.DataFrame(m).rank(axis=1, ascending=False).to_numpy() <= top

    def roll(self, x, n, f, mp=None):
        return getattr(pd.DataFrame(x).rolling(n, min_periods=mp or int(n * .8)), f)().to_numpy()

    def sig(self, name):
        """Wildness: high = wild."""
        k, n = name[:3], int(name[3:])
        if k == "vol":
            return self.roll(self.lr, n, "std")
        if k == "max":
            return self.roll(self.lr, n, "max")
        if k == "abs":
            return self.roll(np.abs(self.lr), n, "median")
        b = self.lr[:, [self.btc]]
        x, y = pd.DataFrame(self.lr), pd.DataFrame(np.repeat(b, self.lr.shape[1], 1))
        mp = int(n * .8)
        beta = (x * y).rolling(n, min_periods=mp).mean() - x.rolling(n, min_periods=mp).mean() * y.rolling(n, min_periods=mp).mean()
        beta = beta / y.rolling(n, min_periods=mp).var(ddof=0)
        if k == "bet":
            return beta.to_numpy()
        if k == "idi":
            v = x.rolling(n, min_periods=mp).var(ddof=0) - beta**2 * y.rolling(n, min_periods=mp).var(ddof=0)
            return np.sqrt(v.clip(lower=0)).to_numpy()
        raise KeyError(name)


def perps(december=True):
    rd = lambda k: pd.read_parquet(R17 / f"{k}.parquet")  # noqa: E731
    cl = pd.read_csv(R / "round20/statarb/data/coins.csv")
    cl = cl[cl.exchange == "binance"]
    keys = [f"binance:{s}" for s in cl.symbol]
    d = {}
    for k, f in (("open", "open"), ("high", "high"), ("close", "close"), ("qv", "qv"), ("fp", "fund_pnl")):
        x = rd(f).reindex(columns=keys)
        x.columns = cl.symbol
        d[k] = x
    if december:
        m = pd.read_parquet(ROOT / "data/cache/miner_all/days.parquet", columns=["sym", "day", "open", "high", "close", "qv"])
        m = m[(m.day >= "2026-12-01") & m.sym.isin(set(cl.symbol))]
        f = pd.read_parquet(ROOT / "data/cache/miner_all/funding.parquet")
        for k in ("open", "high", "close", "qv"):
            d[k] = pd.concat([d[k], m.pivot(index="day", columns="sym", values=k)])
        d["fp"] = pd.concat([d["fp"], f[f.index >= "2026-12-01"].reindex(columns=cl.symbol)])
    maj = {"BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"}
    return Panel(d, (cl.cls == "meme").tolist(), [s in maj for s in cl.symbol])


def run(P, W, H=28, K=4, stop=0., trim=0., stop_slip=.005, k=1.0, parts=False, start=0, off=None):
    """W[t]: weights wanted on facts up to t-1. K accounts that rebalance every H days, H/K days apart; the result is their total.
    off[t]: close everything at that open and open nothing. stop: a short leaves at entry x (1+stop), at the open if that is higher; trim: a short grown past trim x its size is cut back to it."""
    T, N = P.ret.shape
    side = P.side * k
    gone_after = np.array([np.flatnonzero(~np.isnan(P.o[:, i]))[-1] if (~np.isnan(P.o[:, i])).any() else -1 for i in range(N)])
    v, e, v0, E = np.zeros((K, N)), np.full((K, N), np.nan), np.zeros((K, N)), np.full(K, 1.0)
    eq, tu, by = np.ones(T), np.zeros(T), np.zeros((T, N), np.float32) if parts else None
    prev = 1.0
    for t in range(T):
        o, r1 = P.o[t], P.ret[t]
        shut = off is not None and off[t]
        due = range(K) if shut else [j for j in range(K) if t >= start + j * H // K and (t - start - j * H // K) % H == 0]
        pl = np.zeros((K, N))
        tn = 0.0
        for j in due:
            tg = np.where(np.isnan(o) | shut, 0, W[t] * E[j])
            d = np.abs(tg - v[j])
            pl[j] -= d * side
            tn += d.sum()
            fresh = tg * v[j] <= 0
            grow = ~fresh & (np.abs(tg) > np.abs(v[j]))
            with np.errstate(all="ignore"):
                units = np.abs(v[j]) / o
                add = (np.abs(tg) - np.abs(v[j])) / o
                e[j] = np.where(fresh, o, np.where(grow, (units * e[j] + add * o) / (units + add), e[j]))
            v[j], v0[j] = tg, tg
        if v.any():
            dead = (gone_after < t) & (v != 0)
            if dead.any():                                      # it left at the last close
                d = np.where(dead, np.abs(v), 0)
                pl -= d * side
                tn += d.sum()
                v = np.where(dead, 0, v)
            r = np.broadcast_to(np.nan_to_num(r1), v.shape)
            hit = np.zeros(v.shape, bool)
            if stop:
                with np.errstate(all="ignore"):
                    s = e * (1 + stop)
                    hit = (v < 0) & (P.h[t] >= s)
                    r = np.where(hit, np.maximum(o, s) * (1 + stop_slip) / o - 1, r)
            pl += v * (r - P.fp[t])
            v = v * (1 + r)
            cut = np.where(hit, v, 0)
            if trim:
                cut = np.where(~hit & (v < trim * v0) & (v0 < 0), v - v0, cut)
            if stop or trim:
                d = np.abs(cut)
                pl -= d * side
                tn += d.sum()
                v = v - cut
        E = np.maximum(E + pl.sum(1), 0)
        v[E <= 0] = 0
        eq[t] = E.mean()
        tu[t] = tn / K / prev
        if parts:
            by[t] = pl.sum(0) / K / prev
        prev = eq[t] if eq[t] > 0 else 1
    x = pd.Series(eq / np.r_[1, eq[:-1]] - 1, P.idx)
    return (x, pd.Series(tu, P.idx), by) if parts else x


def norm(M):
    s = M.sum(1, keepdims=True)
    return np.where(s > 0, M / np.where(s > 0, s, 1), 0)


def legs(P, S, U, q=.2, ql=None, minn=20, iv=False):
    """Equal parts of the calmest and wildest share; both rows are shifted, so row t knows t-1."""
    rk = pd.DataFrame(np.where(U, S, np.nan)).rank(axis=1, pct=True).to_numpy()
    ok = (~np.isnan(rk)).sum(1, keepdims=True) >= minn
    L, K = (rk <= (ql or q)) & ok, (rk > 1 - q) & ok
    sh = lambda a: np.vstack([np.zeros((1, a.shape[1])), a[:-1]])  # noqa: E731
    return sh(norm(L / np.where(S > 0, S, np.inf)) if iv else norm(L.astype(float))), sh(norm(K / np.where(S > 0, S, np.inf)) if iv else norm(K.astype(float)))


def stat(x):
    x = x.dropna()
    eq = np.r_[1, (1 + x).cumprod()]
    y = len(x) / 365
    m = (1 + x).resample("ME").prod() - 1
    return dict(cagr=(max(eq[-1], 0) ** (1 / y) - 1) * 100, sr=x.mean() / x.std() * 365**.5 if x.std() > 0 else 0, dd=(1 - eq / np.maximum.accumulate(eq)).max() * 100,
                wm=m.min() * 100, vol=x.std() * 365**.5 * 100)


def years(x):
    return " ".join(f"{y % 100}:{v * 100:+.0f}" for y, v in ((1 + x).groupby(x.index.year).prod() - 1).items())


def line(nm, x, log=None, start="2020-07-01", show=True):
    x = x[x.index >= start]
    s = stat(x)
    if show:
        print(f"{nm:44} {s['cagr']:6.1f}% sr{s['sr']:5.2f} dd{s['dd']:5.1f} wm{s['wm']:6.1f} | {years(x)}", flush=True)
    if log:
        with open(HERE / "trials.csv", "a", newline="") as f:
            csv.writer(f).writerow([log, nm, x.index[0].date(), x.index[-1].date(), *(round(s[k], 3) for k in ("sr", "cagr", "dd", "vol")), years(x)])
    return s
