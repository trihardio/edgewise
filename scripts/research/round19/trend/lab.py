"""Data, signals, simulator wrapper and the rolling (choose on the past, trade next year) proof for the trend lab."""
import ctypes
import csv
import itertools
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
R17 = HERE.parents[1] / "round17/data"
MAJ = {"BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"}
lib = ctypes.CDLL(str(HERE / "data/eng.so"))


class Par(ctypes.Structure):
    _fields_ = [(k, ctypes.c_double) for k in "risk katr step capcoin gross trim stopslip kk".split()] + [(k, ctypes.c_int) for k in "maxunits maxpos be".split()]


class Mkt:
    def __init__(self, kind, end=None):
        rd = lambda k: pd.read_parquet(HERE / f"data/{kind}_{k}.parquet" if kind != "perp" else R17 / f"{k}.parquet")  # noqa: E731
        P = {k: rd(k) for k in ("open", "high", "low", "close", "qv")}
        P["fund"] = rd("fund_pnl").reindex(index=P["close"].index, columns=P["close"].columns) if kind == "perp" else P["close"] * 0
        if kind == "perp":                              # reused tickers: a different coin after the date
            for s, day in (("binance:LITUSDT", "2025-12-23"), ("binance:PUMPUSDT", "2025-07-10")):
                for k in P:
                    x = P[k][s].copy()
                    P[k][s + "#1"] = x.where(x.index >= day)
                    P[k][s] = x.where(x.index < day)
        if end:
            P = {k: v[v.index < end] for k, v in P.items()}
        self.kind, self.P = kind, P
        self.idx, self.cols = P["close"].index, P["close"].columns
        for k, v in P.items():
            setattr(self, k, v.to_numpy(np.float32).copy(order="C"))
        c, h, lo = P["close"], P["high"], P["low"]
        pc = c.shift(1)
        tr = np.maximum(h, pc) - np.minimum(lo, pc)
        self.atr = tr.where(pc.notna()).rolling(20, min_periods=15).mean()
        self.ret = c / pc - 1
        self.med = P["qv"].rolling(30, min_periods=20).median()
        self.rank = self.med.rank(axis=1, ascending=False)
        self.age = c.notna().cumsum()
        base = [k.split(":")[-1].split("#")[0] for k in self.cols]
        fee = 5e-4 if kind == "perp" else 1e-3
        self.side = np.array([fee + (2e-4 if b in MAJ else 1e-3) for b in base], np.float32)
        self.btc = c["binance:BTCUSDT" if kind == "perp" else "BTCUSDT"]
        ex = np.array([b in ("BTCUSDT", "ETHUSDT") for b in base])
        U = (self.rank.shift(1) <= 50) & ~ex
        self.altret = self.ret.where(U).clip(-.9, 3).mean(axis=1).fillna(0)          # daily rebalanced top-50 alts, point in time
        self.alt = (1 + self.altret).cumprod()
        ma = c.rolling(50, min_periods=40).mean()
        u2 = (self.rank <= 100) & ma.notna()
        self.breadth = (c > ma).where(u2).mean(axis=1)

    @lru_cache(maxsize=None)
    def regime(self, name):
        b, a = self.btc, self.alt
        up = lambda x, n: x > x.rolling(n, min_periods=int(n * .6)).mean()  # noqa: E731
        t = pd.Series(True, self.idx)
        return {"none": (t, t), "btc100": (up(b, 100), ~up(b, 100)), "btc200": (up(b, 200), ~up(b, 200)), "alt50": (up(a, 50), ~up(a, 50)),
                "alt100": (up(a, 100), ~up(a, 100)), "breadth": (self.breadth > .5, self.breadth < .3),
                "both": (up(b, 100) & up(a, 50), ~up(b, 100) & ~up(a, 50))}[name]

    @lru_cache(maxsize=64)
    def brk(self, N):
        c, h, lo = self.P["close"], self.P["high"], self.P["low"]
        return (c > h.shift(1).rolling(N, min_periods=N).max()).to_numpy(), (c < lo.shift(1).rolling(N, min_periods=N).min()).to_numpy()

    @lru_cache(maxsize=16)
    def feat(self, name):
        c, q = self.P["close"], self.P["qv"]
        if name == "mom30":                             # 30-day return in units of its own volatility
            return (np.log(c / c.shift(30)) / (np.log(c).diff().rolling(30, min_periods=20).std() * 30**.5)).fillna(-9).to_numpy(np.float32)
        if name == "mom90":
            return np.log(c / c.shift(90)).fillna(-9).to_numpy(np.float32)
        if name == "vsurge":
            return (q / q.shift(1).rolling(20, min_periods=15).mean()).fillna(0).to_numpy(np.float32)
        if name == "liq":
            return (-self.rank).fillna(-9999).to_numpy(np.float32)
        if name == "squeeze":                           # Bollinger width in the lowest quarter of its 120 days within the last 5 days
            w = c.rolling(20).std() / c.rolling(20).mean()
            lowq = w <= w.rolling(120, min_periods=60).quantile(.25)
            return lowq.shift(1).rolling(5, min_periods=1).max().fillna(0).to_numpy(np.float32)
        if name == "rs":                                # beats the alt index over 30 days
            return (c / c.shift(30)).div(self.alt / self.alt.shift(30), axis=0).fillna(0).to_numpy(np.float32)
        if name == "ath":                               # highest close of its life
            return (c >= c.cummax()).to_numpy(np.float32)
        raise KeyError(name)


DEF = dict(agemax=99999, N=20, side="L", top=100, bot=0, age=30, reg="none", sreg="btc100", score="mom30", flt="", k=3., kk=0., risk=.01, units=1, step=1.,
           cap=.25, gross=1., trim=0., maxpos=20, exitN=0, flat=False, cost=1., slip=1e-3, sizer="", start=None)


def run(M, **kw):
    p = {**DEF, **kw}
    L, S = M.brk(p["N"])
    U = ((M.rank <= p["top"]) & (M.rank > p["bot"]) & (M.age >= p["age"]) & (M.age <= p["agemax"])).to_numpy()
    bull, bear = M.regime(p["reg"])[0].to_numpy()[:, None], M.regime(p["sreg"])[1].to_numpy()[:, None]
    F = np.ones_like(U)
    for f in filter(None, p["flt"].split("+")):
        F = F & {"squeeze": lambda: M.feat("squeeze") > 0, "vol2": lambda: M.feat("vsurge") > 2, "rs": lambda: M.feat("rs") > 1.2, "ath": lambda: M.feat("ath") > 0}[f]()
    sig = np.zeros(U.shape, np.int8)
    if "L" in p["side"]:
        sig[L & U & bull & F] = 1
    if "S" in p["side"]:
        sig[S & U & bear] = -1
    ex = np.zeros(U.shape, np.int8)
    if p["exitN"]:
        a, b = M.brk(p["exitN"])
        ex |= b.astype(np.int8) | (a.astype(np.int8) << 1)
    if p["flat"]:
        ex |= (~bull).astype(np.int8) | ((~bear).astype(np.int8) << 1)
    score = M.feat(p["score"]) * (-1 if p["side"] == "S" and p["score"] != "liq" else 1)   # shorts take the weakest first
    if p["sizer"] == "":
        size = np.ones(U.shape, np.float32)
    else:
        size = np.broadcast_to(p["sizer_arr"][:, None], U.shape).astype(np.float32).copy()
    T, n = U.shape
    par = Par(p["risk"], p["k"], p["step"], p["cap"], p["gross"], p["trim"], p["slip"] * p["cost"], p["kk"], p["units"], p["maxpos"], 0)
    ret, gro, net = np.zeros(T), np.zeros(T), np.zeros(T)
    tr = np.zeros((60000, 8))
    v = lambda a: np.ascontiguousarray(a).ctypes.data_as(ctypes.c_void_p)  # noqa: E731
    atr = M.atr.to_numpy(np.float32).copy(order="C")
    side = (M.side * p["cost"]).astype(np.float32)
    st = 1 if not p["start"] else int(M.idx.searchsorted(pd.Timestamp(p["start"], tz="UTC")))
    keep = [M.open, M.high, M.low, M.close, M.fund, atr, sig, ex, score, side, size]
    nt = lib.sim(T, n, *[v(a) for a in keep], ctypes.byref(par), st, v(ret), v(gro), v(net), v(tr), len(tr))
    t = pd.DataFrame(tr[:nt], columns="coin in_ out side R pnl units move".split())
    return pd.Series(ret, M.idx), t, pd.Series(gro, M.idx)


def stat(x):
    x = x.dropna()
    eq = (1 + x).cumprod()
    yrs = len(x) / 365
    return dict(cagr=100 * (eq.iloc[-1] ** (1 / yrs) - 1), sr=x.mean() / x.std() * 365**.5 if x.std() > 0 else 0, dd=100 * (1 - eq / eq.cummax().clip(lower=1)).max())


def years(x):
    return " ".join(f"{str(y)[2:]}:{100 * ((1 + v).prod() - 1):+.0f}" for y, v in x.groupby(x.index.year))


def log(family, rows):
    f = HERE / "trials.csv"
    new = not f.exists()
    with f.open("a", newline="") as h:
        w = csv.writer(h)
        if new:
            w.writerow("family config cagr sr dd years".split())
        for cfg, s, y in rows:
            w.writerow([family, cfg, *(round(s[k], 2) for k in ("cagr", "sr", "dd")), y])


def grid(**axes):
    ks = list(axes)
    return [dict(zip(ks, v)) for v in itertools.product(*axes.values())]


def crit(X, how):
    """Score every column of a days x configs array."""
    n = len(X)
    if how == "sharpe":
        return X.mean(0) / np.maximum(X.std(0), 1e-9) * 365**.5
    lg = np.cumsum(np.log1p(X), axis=0)
    cagr = np.expm1(lg[-1] * 365 / n)
    if how == "cagr":
        return cagr
    dd = 1 - np.exp((lg - np.maximum(np.maximum.accumulate(lg, axis=0), 0)).min(0))
    return cagr / np.maximum(dd, .05)


def rolling(D, first, last=2026, k=10, how="mar", window=None, t0=None):
    """D: days x configs of daily returns. Each year: average the k best on earlier days only, trade them that year."""
    out, picks, yr, X = [], {}, D.index.year, D.to_numpy(np.float64)
    ok0 = np.ones(len(D), bool) if not t0 else np.asarray(D.index >= pd.Timestamp(t0, tz="UTC"))
    for y in range(first, last + 1):
        ok = ok0 & (yr < y) & ((yr >= y - window) if window else True)
        best = np.argsort(-crit(X[ok], how), kind="stable")[:k]
        picks[y] = list(D.columns[best])
        out.append(pd.Series(X[yr == y][:, best].mean(1), D.index[yr == y]))
    return pd.concat(out), picks
