"""My own rebuild of the failed-bounce short: signals and an hour-by-hour account. Nothing imported from the lab."""
import json
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent
T0 = pd.Timestamp("2020-01-01", tz="UTC")


def load(path="data/raw.npz"):
    z = np.load(H / path); D = {k: z[k] for k in z.files}
    D["syms"] = json.load(open(H / "data/syms.json")); D["b"] = D["syms"].index("BTCUSDT")
    return D


def indicators(C4, emas=(100, 200, 300)):
    """Wilder RSI(14) and EMAs on 4h closes, each coin from its first bar; NaN until warm (EMA needs `span` bars)."""
    T, N = C4.shape; rsi = np.full((T, N), np.nan, "f4"); E = {n: np.full((T, N), np.nan, "f4") for n in emas}
    for j in range(N):
        ok = np.flatnonzero(np.isfinite(C4[:, j]))
        if len(ok) < 30: continue
        s = pd.Series(C4[ok[0]:ok[-1] + 1, j].astype(float)).ffill(); d = s.diff()
        up = d.clip(lower=0).ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
        dn = (-d.clip(upper=0)).ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
        rsi[ok[0]:ok[-1] + 1, j] = 100 - 100 / (1 + up / dn.replace(0, 1e-12))
        for n in emas:
            E[n][ok[0]:ok[-1] + 1, j] = s.ewm(span=n, adjust=False, min_periods=n).mean()
    return rsi, E


def ranks(QV, minvol=2e6, age=30, skip=None):
    """Rank for day d from the 30 full days up to d-1."""
    q = pd.DataFrame(QV); med = q.rolling(30, min_periods=age).median().shift(1).to_numpy()
    med = np.where(med >= minvol, med, np.nan)
    if skip is not None: med[:, skip] = np.nan
    return pd.DataFrame(med).rank(axis=1, ascending=False).to_numpy()


def signals(C4, rsi, ema, rk, level=60, top=40, trig=True):
    """Rows (hour of the fill, coin, rank). A 4h bar i closes at hour 4(i+1): fill there, rank of that day."""
    s = C4 < ema
    if trig: s[1:] &= (rsi[1:] < level) & (rsi[:-1] >= level); s[0] = False
    i, j = np.nonzero(s); h = 4 * (i + 1); ok = h // 24 < len(rk); i, j, h = i[ok], j[ok], h[ok]
    r = rk[h // 24, j]; ok = r <= top
    o = np.lexsort((r[ok], h[ok])); return h[ok][o], j[ok][o], r[ok][o]


def run(D, sig, hold=336, slots=20, frac=.025, stop=.5, cc=.0015, cb=.0007, btc_fund=False, coin_fund=True, end=None, start=0, hedge=True, detail=False):
    """Hourly account. Equity is marked at hourly opens; each leg is frac of equity at entry, units then fixed.
    A coin that stops trading is closed at its last open. stop: seen at one hourly open, filled at the next."""
    O, F, b, last = D["O"], D["F"], D["b"], D["last"]
    end = end or int(np.flatnonzero(np.isfinite(O[:, b]))[-1]); hs, js, rs = sig
    k = np.searchsorted(hs, start); pos = {}; E = 1.0; day = np.full(end // 24 + 2, np.nan); log = []; gross = np.zeros(end // 24 + 2)
    px = {}
    for h in range(start, end + 1):
        for j, p in list(pos.items()):
            x = O[h, j]; y = O[h, b]; live = np.isfinite(x)
            if not live: x = p["x"]
            if not np.isfinite(y): y = p["y"]
            pnl = -p["u"] * (x - p["x"]) + p["v"] * (y - p["y"])
            fu = coin_fund * F[h, j] * p["u"] * x - (btc_fund * F[h, b] * p["v"] * y if hedge else 0)
            pnl += fu; p["x"], p["y"] = x, y
            why = "time" if live and h >= p["h"] + hold else "stop" if live and p["flag"] else "dead" if h >= last[j] and last[j] < end - 24 else "end" if h == end and detail else ""
            if why:
                c = p["u"] * x * cc + (p["v"] * y * cb if hedge else 0); pnl -= c
                log.append((p["h"], h, j, why, (p["pnl"] + pnl) / p["n"], p["x0"], x, p["r"], (p["pnl"] + pnl))); del pos[j]
            else:
                p["pnl"] += pnl
                if stop and x >= p["x0"] * (1 + stop): p["flag"] = True
            E += pnl
        while k < len(hs) and hs[k] <= h:
            j = js[k]
            if hs[k] == h and len(pos) < slots and j not in pos and j != b and np.isfinite(O[h, j]) and np.isfinite(O[h, b]) and h < last[j]:
                n = frac * E; x, y = float(O[h, j]), float(O[h, b]); c = n * cc + (n * cb if hedge else 0); E -= c
                pos[j] = dict(h=h, u=n / x, v=n / y if hedge else 0., x0=x, x=x, y=y, n=n, flag=False, pnl=-c, r=rs[k])
            k += 1
        if h % 24 == 0: day[h // 24] = E; gross[h // 24] = len(pos)
    if end % 24: day[end // 24 + 1] = E
    s = pd.Series(day, T0 + pd.to_timedelta(np.arange(len(day)), unit="D")).dropna()
    r = s.pct_change().dropna(); r.index = r.index - pd.Timedelta(days=1)      # return earned during that date
    t = pd.DataFrame(log, columns="h0 h1 coin why ret x0 x1 rank pnl".split()); t["sym"] = [D["syms"][j] for j in t.coin]; t["t0"] = T0 + pd.to_timedelta(t.h0, unit="h")
    return r, t, pd.Series(gross[: len(s)], s.index)


def stat(r):
    e = (1 + r).cumprod(); y = len(r) / 365.25
    return dict(cagr=round(100 * (e.iloc[-1] ** (1 / y) - 1), 1), sharpe=round(r.mean() / r.std() * 365 ** .5, 2), dd=round(100 * (1 - e / e.cummax().clip(lower=1)).max(), 1),
                yrs=" ".join(f"{k % 100}:{100 * v:+.0f}" for k, v in ((1 + r).groupby(r.index.year).prod() - 1).items()))


def selftest():
    """One coin doubles its funding-free price path by hand: short 1000 -> 900 with flat BTC must earn frac*10% less costs."""
    O = np.full((400, 2), 100., "f4"); O[336:, 1] = 90; D = dict(O=O, F=np.zeros_like(O), b=0, last=np.array([399, 399]), syms=["B", "X"])
    r, t, _ = run(D, (np.array([0]), np.array([1]), np.array([1])))
    assert abs(t.ret[0] - (.1 - .0015 * 1.9 - .0014)) < 1e-6 and t.h1[0] == 336
    O[10:, 1] = 160; r, t, _ = run(D, (np.array([0]), np.array([1]), np.array([1]))); assert t.why[0] == "stop" and t.h1[0] == 11


selftest()
