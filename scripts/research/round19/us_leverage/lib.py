"""Engine: weights decided at close t, filled at the close of t+1 (LAG=2), 0.05% a side, real leveraged ETF returns after launch."""
import csv
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).parent
P = pd.read_parquet(HERE / "data/panel.parquet"); P["GLD"] = P["GLD"].fillna(0).where(P.index >= P["GLD"].first_valid_index())
Y = pd.read_parquet(HERE / "data/yahoo.parquet")
A = Y["Adj Close"]
FEE = 0.0005
# name: underlying, leverage, yearly drag beyond L*r-(L-1)*tbill before launch (fitted in panel.py, rounded up)
LEV = {"TQQQ": ("NDX", 3, .030), "UPRO": ("SPX", 3, .029), "SOXL": ("SOX", 3, .060), "TMF": ("LTB", 3, .027), "UGL": ("GLD", 2, .025),
       "QLD": ("NDX", 2, .019), "SSO": ("SPX", 2, .019), "TYD": ("ITB", 3, .020)}

def returns():
    R = P[["SPX", "NDX", "SOX", "LTB", "ITB", "GLD", "cash"]].copy()
    for e, (u, L, d) in LEV.items():
        s = (L * P[u] - (L - 1) * P["cash"] - d / 252).clip(lower=-.99)
        x = A[e].reindex(P.index).dropna().pct_change().iloc[1:]
        R[e] = pd.concat([s[s.index < x.index[0]], x]).reindex(P.index)
    return R
R = returns()

def run(W, lag=2, fee=FEE, R=R):
    """W: target weights by day (columns in R); the rest is T-bills. Returns the net daily series and the turnover."""
    H = W.shift(lag).fillna(0); r = R[W.columns].fillna(0); c = R["cash"].fillna(0)
    g = (H * r).sum(axis=1) + (1 - H.sum(axis=1)) * c
    drift = (H * (1 + r)).div(1 + g, axis=0).shift(1).fillna(0)
    t = (H - drift).abs().sum(axis=1)
    return (1 + g) * (1 - fee * t) - 1, t

def st(x, a=None, b=None):
    x = x.loc[a:b].dropna(); e = (1 + x).cumprod(); n = len(x) / 252; c = R["cash"].reindex(x.index)
    return dict(cagr=round(float(e.iloc[-1] ** (1 / n) - 1) * 100, 1), sh=round(float((x - c).mean() / x.std() * 252 ** .5), 2),
                dd=round(float((1 - e / e.cummax().clip(lower=1)).max()) * 100, 1), vol=round(float(x.std()) * 1587, 1))

def years(x): return ((1 + x).groupby(x.index.year).prod() - 1).mul(100).round(1)

def lever(u, L):
    """Weights giving about L times the underlying, from the 1x fund and the 3x fund."""
    e = {"NDX": "TQQQ", "SPX": "UPRO", "SOX": "SOXL", "LTB": "TMF", "ITB": "TYD"}[u]; L = L.clip(0, 3); hi = ((L - 1) / 2).clip(lower=0)
    return pd.DataFrame({u: np.minimum(L, 1 - hi), e: hi})

def hyst(px, n, band):
    """1 above SMA*(1+band), 0 below SMA*(1-band), otherwise the last state."""
    m = px.rolling(n).mean(); s = pd.Series(np.nan, px.index); s[px > m * (1 + band)] = 1; s[px < m * (1 - band)] = 0
    return s.ffill().fillna(0)

def snap(L, step=.25):
    """Trade only when the target has moved by at least step; keeps turnover down."""
    v = L.fillna(0).to_numpy(); o = np.empty(len(v)); cur = 0.
    for i, z in enumerate(v):
        if abs(z - cur) >= step or (z == 0 and cur != 0): cur = z
        o[i] = cur
    return pd.Series(o, L.index)

def log(rows):
    f = HERE / "trials.csv"; new = not f.exists()
    with f.open("a", newline="") as h:
        w = csv.writer(h)
        if new: w.writerow(["stage", "name", "from", "cagr", "sharpe", "maxdd", "vol"])
        for s, n, a, d in rows: w.writerow([s, n, a, d["cagr"], d["sh"], d["dd"], d["vol"]])

I = (1 + P[["SPX", "NDX", "SOX", "LTB", "ITB", "GLD"]].fillna(0)).cumprod()

# --- fills at the next open -------------------------------------------------------------------------------------------
def on_id():
    """Overnight (close to open) and intraday (open to close) returns. No open known: all of the day counts as overnight,
    so a new position fills at the close of t+1. Before launch: leverage times the 1x fund's own parts."""
    on, idr = {}, {}
    base = {"NDX": "QQQ", "SPX": "SPY", "SOX": "SMH", "LTB": "TLT", "ITB": "IEF", "GLD": "GLD"}
    for u, t in base.items():
        o, c = Y["Open"][t].reindex(P.index), Y["Close"][t].reindex(P.index)
        i = (c / o - 1).fillna(0); on[u] = (1 + P[u]) / (1 + i) - 1; idr[u] = i
    for e, (u, L, d) in LEV.items():
        o, c = Y["Open"][e].reindex(P.index), Y["Close"][e].reindex(P.index); i = c / o - 1; n = (1 + R[e]) / (1 + i) - 1
        si = L * idr[u]; sn = (1 + R[e]) / (1 + si) - 1; real = i.notna() & A[e].reindex(P.index).shift(1).notna()
        on[e] = n.where(real, sn); idr[e] = i.where(real, si)
    on["cash"], idr["cash"] = R["cash"], R["cash"] * 0
    return pd.DataFrame(on), pd.DataFrame(idr)
ON, ID = on_id()

def run_open(W, fee=FEE):
    """Target set at close t, traded at the open of t+1."""
    new, old = W.shift(1).fillna(0), W.shift(2).fillna(0); a, b, c = (x.loc[W.index].fillna(0) for x in (ON[W.columns], ID[W.columns], R["cash"]))
    g1 = (old * a).sum(axis=1) + (1 - old.sum(axis=1)) * c
    d = (old * (1 + a)).div(1 + g1, axis=0); t = (new - d).abs().sum(axis=1)
    g2 = (new * b).sum(axis=1)
    return (1 + g1) * (1 - fee * t) * (1 + g2) - 1, t
