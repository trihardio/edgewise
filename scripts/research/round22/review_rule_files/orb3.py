"""The strong-stock state and slow exit of Opening Range v4 on daily bars: a stand-in for the years without hourly bars. Same gates (bull, breadth 50 over half, breadth 20 under 65%).
Hourly lengths / 7; ATR multiples / sqrt(7) (checked on the overlap). Not the claim: only a look at other years."""
import numpy as np, pandas as pd
from yhl import *
from orb import B20, B50, LAB
O, Hi, Lo, C, R, V = (pd.DataFrame(Z[k]).astype("float64") for k in "OHLCRV"); p = C.ffill(limit=5); x = p.where(C.notna())
tr = np.fmax(Hi - Lo, np.fmax((Hi - p.shift(1)).abs(), (Lo - p.shift(1)).abs())); a = lambda n: tr.ewm(alpha=1 / n, adjust=False, min_periods=n).mean(); e = lambda n: p.ewm(span=n, adjust=False, min_periods=n).mean()
a10, a3 = a(10), a(3); e10 = e(10); val = (R * V).fillna(0).rolling(20).mean()
sc = (100 * (p / p.shift(5) - 1) > 7.5).astype(int) + (x > 1.06 * e10) + (x > 1.11 * e(50)) + (e10 > 1.02 * e10.shift(5)) + ((p - p.shift(5)).abs() / p.diff().abs().rolling(5).sum() > .66) + (val > 12e9)
st = (x > e(5)) & ((a3 / p).rolling(50).rank(pct=True) < .75) & (V / V.rolling(20).mean() < 2) & (sc >= 3) & (Hi != Lo); st = st.to_numpy().copy(); st[:, [len(c) != 4 for c in SYM]] = False
liq = (Z["R"] * Z["V"]); liq = pd.DataFrame(np.nan_to_num(liq)).rolling(20).median().to_numpy() >= 1e9
g = (B50 > .5) & (B20 < .65); ex = (x < p.rolling(10).max() - 6 / 7 ** .5 * a10).to_numpy(); atr = (a10).to_numpy("float32")
for nm, gate in (("bull gate", LAB > 0), ("no bull gate", np.ones(len(LAB), bool))):
    s = st & liq & (g & gate)[:, None]; logs = []; M = pd.concat([run(s, ex, stopk=5 / 7 ** .5, seed=i, start="2010-01-04", slots=99, risk=.01, wmax=.2, atr=atr, log=logs, const=True) for i in range(5)], axis=1); r = M.mean(axis=1)
    t = pd.DataFrame(logs, columns="sym buy sell e x R ret hold size".split()); print(nm, "R by year", t.groupby(t.buy.dt.year).R.mean().round(2).to_dict(), "trades a run", (t.groupby(t.buy.dt.year).size() // 5).to_dict()); print("  years", {k: float(v) for k, v in years(r).items()})
    for u, v in (("2013", "2019"), ("2020-06", "2022"), ("2023", "2025-04-23"), ("2025-04-24", "2026")): print("  ", u, v, {k: float(z) for k, z in stats(r[u:v]).items()})
