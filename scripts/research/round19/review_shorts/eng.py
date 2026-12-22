"""Own rebuild of "Listing Short 2": daily features, C trade walk, daily portfolio with a hedge."""
import ctypes, sys
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent
sys.path[:0] = [str(H.parent.parent / "round16/p2_crypto"), str(H.parent.parent / "round16/p2_data")]
import lib
P = H.parent.parent / "round17/data"
C = ctypes.CDLL(str(H / "data/sim.so")).trade
dp = np.ctypeslib.ndpointer(np.float64, flags="C")
D = ctypes.c_double; L = ctypes.c_long; I = ctypes.c_int
C.argtypes = [dp, L, L, D, D, D, D, I, D, I, D, D, I, dp, dp, dp]; C.restype = I
X = np.ascontiguousarray(np.load(H / "data/bars.npz")["X"])
M = pd.read_csv(H / "data/meta.csv")
M["cls"] = M.key.map(lambda k: lib.coin_class(k.split(":")[1]))
D0 = pd.Timestamp("2020-01-01", tz="UTC"); E0 = D0.value // 86_400_000_000_000
NDAY = 2526


def days(x):
    """Daily bars of one coin from its hourly rows; index = epoch day."""
    d = (x[:, 0] // 24).astype(int)
    f = np.r_[True, d[1:] != d[:-1]]; s = np.flatnonzero(f)
    return pd.DataFrame({"i": s, "open": x[s, 1], "high": np.maximum.reduceat(x[:, 2], s), "low": np.minimum.reduceat(x[:, 3], s),
                         "close": x[np.r_[s[1:], len(x)] - 1, 4], "qv": np.add.reduceat(x[:, 5], s)}, index=d[s])


def candidates():
    """Every coin-day from age 1 to 60 with the features known at 00:00 UTC (all from finished days)."""
    out = []
    for r in M.itertuples():
        g = days(X[r.i0:r.i1]); born = g.index[0]
        vol = np.sqrt((((np.log(g.high / g.low)) / 1.665) ** 2).rolling(14, min_periods=1).mean())
        rng = (g.high - g.low)
        clv = ((g.close - g.low) / rng.where(rng > 0)).fillna(0.5)
        f = pd.DataFrame({"i": r.i0 + g.i, "vol": vol.shift(), "clv5": clv.rolling(5, min_periods=1).mean().shift(),
                          "down": (g.close < g.close.shift()).shift(), "qv14": g.qv.rolling(14, min_periods=1).median().shift(),
                          "hh5": (np.maximum(g.high.rolling(5, min_periods=1).max() - g.close, .05 * g.close) / g.close).shift(),
                          "ret5": g.close.pct_change(5, fill_method=None).shift()})
        f["age"] = f.index - born; f["day"] = f.index - E0
        f = f[(f.age >= 1) & (f.age <= 90) & (f.i < r.i1)]
        ok = X[f.i.to_numpy(int), 0] % 24 == 0          # needs a real 00:00 bar
        f = f[ok]; f["k"] = r.Index
        out.append(f)
    c = pd.concat(out, ignore_index=True)
    c["down"] = c.down.fillna(False).astype(bool)
    return c


_b = [np.zeros(400), np.zeros(400), np.zeros(4)]


def run_trade(i, k, d, k1=1., f1=.5, k2=2., be=1, trail=0., maxd=60, slip=1., extra=0., delay=0, tf=1):
    r = M.iloc[k]; cost = 0.0005 if r.key.startswith("binance") else 0.00055
    cost = slip * (cost + (0.01 if r.cls == "meme" else 0.0002 if r.cls == "major" else 0.001))
    x = X[r.i0:r.i1]
    m = C(x, len(x), int(i - r.i0) + delay, d, k1, f1, k2, be, trail, maxd, cost, extra, tf, *_b)
    return _b[0][:m].copy(), _b[1][:m].copy(), _b[2].copy()


def trades(c, reenter=True, **kw):
    """One position a coin (over both venues). reenter: a new trade may open after the last one closed."""
    c = c.assign(coin=M.coin.to_numpy()[c.k]).sort_values(["day", "k"])
    busy, out = {}, []
    for r in c.itertuples():
        if busy.get(r.coin, -1) > r.day:
            continue
        p, v, o = run_trade(r.i, r.k, r.d, **kw)
        busy[r.coin] = int(o[2] // 24) - E0 + 1 if reenter else 10**6
        out.append((r.day, r.k, r.d, p, v, o[1], o[0]))
    return pd.DataFrame(out, columns=["day", "k", "d", "pnl", "val", "R", "ret"])


def book(t, hret=None, hcost=0.00105, risk=.01, cap=.10, gross=1.0):
    """Daily returns. Entries at 00:00 sized on the prior close equity; hedge = same dollars, reset each 00:00."""
    eq, r, gr = 1.0, np.zeros(NDAY), np.zeros(NDAY)
    pnl, val = np.zeros(NDAY + 200), np.zeros(NDAY + 200); hp = 0.0
    by = {d: g for d, g in t.groupby("day")}
    for d in range(NDAY):
        opn = val[d - 1] if d else 0.0
        if d in by:
            g = by[d]; w = np.minimum(risk / g.d.to_numpy(), cap) * eq
            room = max(gross * eq - opn, 0); w = w * min(1, room / w.sum())
            for wi, p, v in zip(w, g.pnl, g.val):
                pnl[d:d + len(p)] += wi * p; val[d:d + len(v)] += wi * v
            opn += w.sum()
        day = pnl[d]
        if hret is not None:
            day += opn * hret[d] - hcost * abs(opn - hp); hp = opn * (1 + hret[d])
        gr[d] = opn / eq; r[d] = day / eq; eq += day
    return pd.Series(r, pd.date_range(D0, periods=NDAY)), gr


def stats(r):
    e = (1 + r).cumprod(); y = len(r) / 365.25
    return dict(cagr=round(100 * (e.iloc[-1] ** (1 / y) - 1), 1), sharpe=round(r.mean() / r.std() * 365 ** .5, 2),
                dd=round(100 * (1 - e / np.maximum(e.cummax(), 1)).max(), 1),
                years={k: round(100 * ((1 + g).prod() - 1)) for k, g in r.groupby(r.index.year)})


def hedge():
    """Daily total return of BTC perp and of an equal basket of the 60 most traded perps older than 180 days."""
    p = H / "data/hedge.parquet"
    if p.exists():
        return pd.read_parquet(p)
    c = pd.read_parquet(P / "close.parquet"); q = pd.read_parquet(P / "qv.parquet"); f = pd.read_parquet(P / "fund.parquet").reindex_like(c).fillna(0)
    ret = c / c.shift() - 1 - f
    age = c.notna().cumsum().shift()
    old = age > 180
    liq = q.rolling(30, min_periods=20).mean().shift().where(old & c.shift().notna())
    nob = [x for x in c if lib.coin_class(x.split(":")[1]) != "major"]
    top = liq[nob].rank(axis=1, ascending=False) <= 60
    r = ret[nob].where(top)
    w = top.div(top.sum(axis=1).clip(lower=1), axis=0)
    alt = (w * r.fillna(0)).sum(axis=1)
    drift = (w * (1 + r.fillna(0))).div(1 + alt, axis=0)
    turn = (w.shift(-1) - drift).abs().sum(axis=1).shift().fillna(0)
    h = pd.DataFrame({"btc": ret["binance:BTCUSDT"].fillna(0), "alt": alt, "turn": turn, "n": top.sum(axis=1)})
    h.to_parquet(p); return h
