"""Reviewer loader: raw Yahoo files -> wide panels. Written before opening the lab's code."""
import pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).parent
D = H.parent / "wildcard" / "data"
def load(fix=True):
    f = {}
    for p in sorted((D / "cef").glob("*.parquet")):
        n = D / "cefnav" / f"X{p.stem}X.parquet"
        if n.exists():
            f[p.stem] = (pd.read_parquet(p), pd.read_parquet(n))
    cal = pd.read_parquet(D / "cef" / "GAB.parquet").index  # NYSE calendar from an old liquid fund
    cal = cal[cal >= "1999-01-01"]
    def wide(i, c):
        return pd.DataFrame({k: v[i][c][~v[i].index.duplicated()] for k, v in f.items()}).reindex(cal).astype("float64")
    out = {c: wide(0, c) for c in ["open", "high", "low", "close", "volume", "adj", "div"]}
    out["nav"] = wide(1, "close"); out["navdiv"] = wide(1, "div"); out["navadj"] = wide(1, "adj")
    return repair(out) if fix else out
def repair(o):
    """Yahoo splits. (1) DHY and IGR: price back-adjusted only to 2026-01-02 while dividends are adjusted for all years, so 'adj'
    overstates their income 10x and 3x a month. (2) NAV files never back-adjust, so funds that later reverse-split
    look >45% rich or cheap and drop out of history: scale the old NAV instead."""
    o["nav"].loc[:"2009-04-08", "SRV"] = np.nan          # price and NAV disagree by 4x, cause unknown
    for k in o["close"]:
        for t in (["2026-01-02"] if k in ("DHY", "IGR") else []):
            m = o["close"].index < t; f = {"DHY": 10, "IGR": 3}[k]
            for c in ("open", "high", "low", "close"): o[c].loc[m, k] *= f
            o["volume"].loc[m, k] /= f
        q = np.log(o["close"][k] / o["nav"][k])
        a, b = q.shift(1).rolling(10, min_periods=5).median(), q[::-1].rolling(10, min_periods=5).median()[::-1]
        j = (b - a); hit = j.abs() > .4
        while hit.any():                                   # last break first; keep the sharpest day of each cluster
            t = hit[hit].index[-1]; w = j[hit].loc[t - pd.Timedelta(days=25):t]; t = w.abs().idxmax()
            dq = q.diff().loc[t - pd.Timedelta(days=15):t + pd.Timedelta(days=15)]; t = dq.abs().idxmax() if dq.notna().any() else t
            x = np.exp(-j[t]); f = round(x) if x > 1 else 1 / round(1 / x)
            if f in (0, 1) or abs(np.log(f / x)) > .12: hit.loc[t - pd.Timedelta(days=25):] = False; print("skip", k, t.date(), round(x, 2)); continue
            print("nav", k, t.date(), "x", round(x, 2), "->", f); o["nav"].loc[o["nav"].index < t, k] *= f
            q = np.log(o["close"][k] / o["nav"][k]); a, b = q.shift(1).rolling(10, min_periods=5).median(), q[::-1].rolling(10, min_periods=5).median()[::-1]
            j = b - a; old = hit; hit = (j.abs() > .4) & (j.index < t)
    r = (o["close"] + o["div"].fillna(0)) / o["close"].shift() - 1
    o["adj"] = (1 + r.fillna(0)).cumprod().where(o["close"].notna())
    return o
