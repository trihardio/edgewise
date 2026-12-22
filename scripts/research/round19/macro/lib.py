"""Macro lab engine. Signals on closes up to day t, filled at the close of t+1, earning from t+1 to t+2.
Returns are excess returns on futures (no interest on collateral)."""
import numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).parent / "data"
ANN = np.sqrt(252)

def load(maxcost=0.10, ext=False):
    m = pd.read_csv(D / "meta.csv").set_index("i")
    m = m[m.costvol <= maxcost]
    m["cls"] = m.cls.replace({"Vol": "Equity"})        # VIX futures share the equity risk budget
    p = {k: pd.read_parquet(D / f"{'e' if ext else 'p'}_{k}.parquet")[m.index].astype(float) for k in ("px", "chg", "carry", "spr", "fwdgap")}
    idx = p["px"].index[p["px"].notna().sum(axis=1) > 3]
    return m, {k: v.reindex(idx) for k, v in p.items()}

class Book:
    def __init__(s, m, p, start="1980"):
        s.m, s.p = m, p
        s.live = p["px"].notna()
        s.px = p["px"].ffill(limit=10)
        s.chg = p["chg"].fillna(0).where(s.px.notna())
        v = p["chg"].ewm(span=35, min_periods=40).std()
        slow = v.rolling(2520, min_periods=250).mean()
        s.vol = (0.7 * v + 0.3 * slow.fillna(v)).ffill(limit=10)          # price units a day
        s.vol = s.vol.where(s.vol > 1e-12)
        s.z = (s.chg / s.vol.shift(1)).clip(-20, 20)                        # daily return in units of yesterday's vol
        s.cum = s.chg.fillna(0).cumsum().where(s.px.notna())
        s.ann = s.px.abs() / s.vol                                          # price per unit of daily vol
        s.cls = m.cls
        yr = s.px.index.year
        mult = np.where(yr < 2000, 3.0, np.where(yr < 2010, 2.0, 1.0))       # assumption: trading was dearer earlier
        s.cv = pd.DataFrame(np.outer(mult, m.costvol.clip(lower=0.01)), s.px.index, m.index)
        s.ryr = m.ryr

    def norm(s, f, cap=2.0):
        """Scale to average absolute value 1 using only the past (pooled over markets), cap at 2."""
        a = f.abs().mean(axis=1).expanding(250).mean().shift(1)
        return f.div(a, axis=0).clip(-cap, cap)

    def weights(s, live):
        """Equal risk to each asset class, equal inside the class."""
        n = live.T.groupby(s.cls).transform("sum").T
        k = (live.T.groupby(s.cls).sum() > 0).sum()
        return live.astype(float).div(n.where(n > 0)).div(k.where(k > 0), axis=0)

    def run(s, f, k=1.0, lag=2, w=None, gross=False, buffer=0.0):
        """f: forecast (average size about 1). Returns daily pnl in units of vol (book not yet scaled)."""
        f = f.where(s.live.rolling(5, min_periods=1).max() > 0)
        w = s.weights(f.notna()) if w is None else w
        pos = (f * w).fillna(0)                                             # risk units
        h = pos.shift(lag).fillna(0)
        y = (h * s.z).sum(axis=1)
        if gross: return y
        # trade cost: change in contracts, measured in vol units, plus two sides at each roll
        c = h / s.vol.shift(1)
        tr = (c.diff().abs() * s.vol.shift(1)).fillna(0)
        roll = h.abs() * (2 * s.ryr / 252)
        return y - k * ((tr + roll) * s.cv).sum(axis=1)

def lever(y, target=.10, n=60, cap=None):
    """Scale a pnl stream to a target yearly vol from its own past, known two days before."""
    v = np.sqrt((y ** 2).ewm(halflife=n, min_periods=125).mean()) * ANN
    v = v.where(v > 1e-9); v = v.clip(lower=.3 * v.expanding(60).median())    # idle spells must not blow up the size
    return (target / v).shift(2)

def stat(y):
    y = y.dropna(); s = y.std() * ANN
    if not s: return dict(sr=0, cagr=0, vol=0, dd=0)
    e = (1 + y).cumprod(); 
    return dict(sr=round(y.mean() * 252 / s, 2), cagr=round(100 * (e.iloc[-1] ** (252 / len(y)) - 1), 1), vol=round(100 * s, 1), dd=round(100 * (1 - e / e.cummax()).max(), 1))

def sr(y):
    y = y.dropna(); return y.mean() / y.std() * ANN if len(y) > 60 and y.std() > 0 else np.nan
PER = [("80-89", "1980", "1989"), ("90-99", "1990", "1999"), ("00-09", "2000", "2009"), ("10-17", "2010", "2017"), ("18-24", "2018", "2024")]
def row(y): return " ".join(f"{sr(y[a:b]):6.2f}" for _, a, b in PER)

def log(rows):
    """Append versions to trials.csv: family, version, period, sharpe..."""
    f = Path(__file__).parent / "trials.csv"; d = pd.DataFrame(rows)
    if f.exists(): d = pd.concat([pd.read_csv(f), d])
    d.drop_duplicates(["family", "version"], keep="last").to_csv(f, index=False)

def trial(fam, ver, y, start="1980"):
    y = y[start:]; return dict(family=fam, version=ver, start=str(y.first_valid_index())[:10], end=str(y.index[-1])[:10], sharpe=round(sr(y), 3), sharpe_2000=round(sr(y["2000":]), 3), sharpe_2018=round(sr(y["2018":]), 3))
