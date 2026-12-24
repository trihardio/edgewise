"""Commodity panel and simulator. Real contracts with real rolls to 28 March 2024 (round 19's build of pysystemtrade's files), rebuilt from Yahoo after it.
A signal known at the close of day t is filled at the close of t+1 and earns from t+2 on. Returns are over cash (futures)."""
import warnings, numpy as np, pandas as pd
from pathlib import Path
warnings.filterwarnings("ignore")
H = Path(__file__).resolve().parent; D = H / "data"; RS = H.parents[1]; M19 = RS / "round19/macro/data"; ANN = np.sqrt(252)
SEC = dict(CRUDE_W="energy", HEATOIL="energy", GASOILINE="energy", GAS_US="energy", GASOIL="energy", GOLD="precious", SILVER="precious", PLAT="precious", PALLAD="precious", COPPER="base",
           CORN="grain", WHEAT="grain", REDWHEAT="grain", SOYBEAN="grain", SOYMEAL="grain", SOYOIL="grain", OATIES="grain", RICE="grain",
           COFFEE="soft", COCOA="soft", COTTON2="soft", SUGAR11="soft", OJ="soft", LIVECOW="meat", LEANHOG="meat", FEEDCOW="meat")
NAME = dict(CRUDE_W="WTI oil", HEATOIL="Heating oil", GASOILINE="Gasoline", GAS_US="Natural gas", GASOIL="Gasoil", GOLD="Gold", SILVER="Silver", PLAT="Platinum", PALLAD="Palladium", COPPER="Copper", CORN="Corn", WHEAT="Wheat", REDWHEAT="Kansas wheat",
            SOYBEAN="Soybeans", SOYMEAL="Soybean meal", SOYOIL="Soybean oil", OATIES="Oats", RICE="Rice", COFFEE="Coffee", COCOA="Cocoa", COTTON2="Cotton", SUGAR11="Sugar", OJ="Orange juice", LIVECOW="Live cattle", LEANHOG="Lean hogs", FEEDCOW="Feeder cattle")
C = list(SEC)
def sr(y): return float(y.mean() / y.std() * ANN) if len(y.dropna()) > 60 and y.std() > 0 else np.nan
def panel():
    m = pd.read_csv(M19 / "meta.csv").set_index("i").loc[C]
    e = {k: pd.read_parquet(M19 / f"e_{k}.parquet") for k in ("px", "chg", "carry")}; p = {k: pd.read_parquet(M19 / f"p_{k}.parquet") for k in ("px", "chg", "carry", "spr")}
    o = {k: pd.DataFrame({c: (e[k][c] if c in e[k] else p[k][c]) for c in C}).astype(float) for k in ("px", "chg", "carry")}
    ix = o["px"].index[(o["px"].notna().sum(axis=1) > 3) & (o["px"].index.dayofweek < 5)]
    px = o["px"].reindex(ix).ffill(limit=10); den = px.shift(1).abs()
    r = (o["chg"].reindex(ix) / den).where(px.notna()); k = (o["carry"].reindex(ix) / px.abs()).ffill(limit=10); s = p["spr"][C].astype(float).reindex(ix) / den
    return m, px, r, k, s
def stat(y):
    y = y.dropna(); e = (1 + y).cumprod(); n = len(y) / 252
    return dict(cagr=round(100 * (e.iloc[-1] ** (1 / n) - 1), 1), vol=round(100 * y.std() * ANN, 1), sr=round(sr(y), 2), dd=round(100 * (1 - e / e.cummax()).max(), 1))
def yearly(y): return " ".join(f"{str(a)[2:]}:{100 * ((1 + g).prod() - 1):.0f}" for a, g in y.groupby(y.index.year))
def vol(r):
    v = r.ewm(halflife=25, min_periods=40).std() * ANN; return (.7 * v + .3 * v.rolling(1000, min_periods=120).mean().fillna(v)).clip(lower=.04)
def rank(f, need=6, by=None):
    """Place among the others today, -1 (lowest) to 1 (highest); `by`: rank inside groups instead of over all."""
    if by is not None:
        o = [rank(f[g], 2) for g in ([c for c in f if by[c] == s] for s in dict.fromkeys(by[c] for c in f)) if len(g) > 1]; return pd.concat(o, axis=1).reindex(columns=f.columns)
    n = f.notna().sum(axis=1); return (2 * f.rank(axis=1).sub(1).div(n - 1, axis=0) - 1).where(n >= need)
def size(f, r, risk=.10, smooth=10):
    """Forecast to weights: equal risk a market, about 10% for the book if markets were unrelated; averaged over the last `smooth` days, which is every possible start day at once."""
    v = vol(r); q = np.sqrt((f ** 2).sum(axis=1)).clip(lower=1e-9)
    return (f / v * risk).div(q, axis=0).fillna(0).rolling(smooth, min_periods=1).mean()
def costs(m, ix, cols):
    y = ix.year; mult = np.where(y < 2000, 3., np.where(y < 2010, 2., 1.)); c = pd.DataFrame(np.outer(mult, m.costbp[cols] / 1e4), ix, cols); return c, c * (2 * m.ryr[cols] / 252)
def run(W, r, cost, k=1., lag=2):
    h = W.shift(lag).fillna(0); c, hc = (x.reindex(W.index)[W.columns] for x in cost)
    return (h * r.reindex(W.index)[W.columns].fillna(0) - k * h.diff().abs().fillna(0) * c - k * h.abs() * hc).sum(axis=1)
def live(y): nz = np.flatnonzero(y.to_numpy()); return y.iloc[nz[0]:] if len(nz) else y
def scale(W, r, cost, target=.10, cap=1.):
    """Book to a target risk from its own last 60 days, then total size at most `cap` times the account."""
    y = run(W, r, cost, 0); v = (y.rolling(60, min_periods=30).std() * ANN).clip(lower=.01); q = W.mul((target / v).clip(upper=6), axis=0)
    g = q.abs().sum(axis=1); return q.mul((cap / g).clip(upper=1).where(g > 0, 0), axis=0)
LOG = H / "trials.csv"
def log(fam, ver, y, y2):
    k = f"{fam},{str(ver).replace(',', ';')},"; old = LOG.read_text() if LOG.exists() else ""
    if not old: LOG.write_text("family,version,start,end,sharpe,sharpe_2x,to_2009,y10_17,y18_24q1,since_apr24\n")
    if "\n" + k in old: return
    with open(LOG, "a") as h: h.write(k + f"{str(y.index[0])[:10]},{str(y.index[-1])[:10]},{sr(y):.3f},{sr(y2):.3f},{sr(y[:'2009']):.3f},{sr(y['2010':'2017']):.3f},{sr(y['2018':'2024-03']):.3f},{sr(y['2024-04':]):.3f}\n")
def line(nm, y, y2, W=None):
    y = live(y); y2 = y2[y.index[0]:]
    print(f"{nm[:30]:30s} {y.index[0].year} net {sr(y):5.2f} 2x {sr(y2):5.2f} | <00 {sr(y[:'1999']):5.2f} 00s {sr(y['2000':'2009']):5.2f} 10-17 {sr(y['2010':'2017']):5.2f} 18-24 {sr(y['2018':'2024-03']):5.2f} Apr24+ {sr(y['2024-04':]):5.2f}" + (f" turn {W.diff().abs().sum(axis=1).mean() * 252 / max(W.abs().sum(axis=1).mean(), 1e-9):.0f}" if W is not None else ""), flush=True)
