"""Reviewer's rebuild of the Physical book, written from the claim's text before opening the lab's code."""
import sys, numpy as np, pandas as pd, warnings
from data_ import D, LD
warnings.filterwarnings("ignore")
ANN = np.sqrt(252)
R0 = pd.read_parquet(D / "fut.parquet"); R0.index = R0.index.astype("datetime64[ns]")
META = pd.read_csv(D / "meta.csv").set_index("i"); DAYS = R0["1990":].index
sr = lambda y: y.mean() / y.std() * ANN if y.std() > 0 else np.nan
def stat(y):
    e = (1 + y).cumprod(); return dict(cagr=round(100 * (e.iloc[-1] ** (252 / len(y)) - 1), 2), vol=round(100 * y.std() * ANN, 2), sr=round(sr(y), 3), dd=round(100 * (1 - e / e.cummax()).max(), 1))
def vol(r): return r.ewm(halflife=30, min_periods=40).std() * ANN
def unit(f, n):                                   # divide by its own trailing mean size, cap 2
    return (f / f.abs().rolling(n, min_periods=250).mean().shift(1)).clip(-2, 2)
def daily(s, lag_days, limit=20):                 # weekly series -> known from week end + lag_days
    s = s.copy(); s.index = s.index + pd.Timedelta(days=lag_days); s = s[~s.index.duplicated(keep="last")]
    return s.reindex(DAYS.union(s.index)).ffill(limit=limit).reindex(DAYS)

# ---------- crops
CROP = {"CORN": "corn", "SOYBEAN": "soybeans", "SOYMEAL": "meal", "SOYOIL": "oil", "WHEAT": "srw", "REDWHEAT": "hrw", "COTTON2": "cotton", "RICE": "rice"}
def crop_features(lag=8, cmap=CROP):
    e = pd.read_parquet(D / "esr.parquet"); F = {}
    for i, c in cmap.items():
        x = e[e.c == c].set_index("w").sort_index(); x = x.reindex(pd.date_range(x.index[0], x.index[-1], freq="7D"))
        net, ex, out = x.net + x.nnet, x.exp, x.out + x.nout
        base = ex.shift(1).rolling(260, min_periods=200).mean()
        f = {f"net{n}": net.rolling(n, min_periods=max(1, int(n * .9))).sum() / n for n in (1, 4, 13, 26, 52)}
        f |= {f"shp{n}": ex.rolling(n, min_periods=max(1, int(n * .9))).sum() / n for n in (4, 13, 26, 52)}
        f |= {"out": out, "outd4": out.diff(4), "outd13": out.diff(13), "lcom": np.log((out + ex.rolling(26, min_periods=23).sum()).clip(lower=1))}
        for k, v in f.items():
            norm = pd.concat([v.shift(52 * y + d) for y in range(1, 6) for d in range(-2, 3)], axis=1)
            nm = norm.mean(axis=1).where(norm.notna().sum(axis=1) >= 15)
            s = (v - nm) / (1 if k == "lcom" else base)
            F.setdefault(k, {})[i] = unit(daily(s, lag), 750)
    F = {k: pd.DataFrame(v) for k, v in F.items()}
    mean = lambda ks: unit(sum(F[k].fillna(0) for k in ks).where(F[ks[0]].notna()) / len(ks), 750)
    a = list(F); F["b_net"] = mean([k for k in a if k.startswith("net")]); F["b_shp"] = mean([k for k in a if k.startswith("shp")]); F["b_out"] = mean(["out", "outd4", "outd13", "lcom"]); F["b_all"] = mean(a)
    return F

def futcost(cols):
    y = DAYS.year; mult = np.where(y < 2000, 3., np.where(y < 2010, 2., 1.))
    c = pd.DataFrame(np.outer(mult, META.costbp[cols] / 1e4), DAYS, cols); return c, META.ryr[cols]
def run(W, k=1.0, lag=2, ret=None, cost=None, hold=None):
    """W: weights decided at close t; filled at close t+1; earns from t+2's return on. Returns net daily."""
    r = R0.reindex(DAYS)[W.columns] if ret is None else ret; h = W.shift(lag).fillna(0)
    if cost is None: c, ry = futcost(W.columns); hold = c * (2 * ry / 252)
    else: c = cost
    return (h * r.fillna(0)).sum(axis=1) - k * ((h.diff().abs() * c).sum(axis=1) + (h.abs() * hold).sum(axis=1))
def size(f, risk=.10):                            # equal risk per market, book-level scaling comes later
    v = vol(R0.reindex(DAYS)[f.columns]); n = f.notna().sum(axis=1).clip(lower=1); return (f * risk / v).div(np.sqrt(n), axis=0).where(f.notna(), 0).clip(-5, 5)

if __name__ == "__main__":
    F = crop_features(); rows = []
    for k, f in F.items():
        f = f["1994":]; y = run(size(f).reindex(DAYS).fillna(0))["1996":]; y2 = run(size(f).reindex(DAYS).fillna(0), 2)["1996":]
        rows.append([k, sr(y), sr(y["1996":"2004"]), sr(y["2005":"2014"]), sr(y["2015":]), sr(y2)])
    print(pd.DataFrame(rows, columns=["v", "all", "96-04", "05-14", "15-26", "2x"]).round(2).to_string())
