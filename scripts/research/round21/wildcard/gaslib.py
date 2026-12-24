"""Petrol: AAA daily national average, its own past and petrol futures -> chance that tomorrow's print is above a strike."""
import numpy as np, pandas as pd, pathlib
from scipy import stats
D = pathlib.Path(__file__).parent; NC = ["t", "o", "c", "r", "v", "f", "x"]
QC = ["t", "ts", "bid", "ask", "bidh", "bidl", "askh", "askl", "pl", "ph", "pm", "vol", "oi"]


def markets(k="d"):
    m = pd.read_csv(D / f"data/gas/{k}.tsv", sep="\t", names=NC); m["d"] = pd.to_datetime(m.t.str.split("-").str[1], format="%y%b%d"); m["x"] = pd.to_numeric(m.x, errors="coerce")
    return m


def series(m):
    a = m[m.x.notna()].groupby("d").x.first(); return a.asfreq("D")


def rbob():
    p = pd.read_parquet(D.parents[1] / "round20/idx_links/data/world/RB_F.parquet"); s = p.set_index(pd.to_datetime(p.date)).close.dropna(); s = s[~s.index.duplicated(keep="last")]; s.index = s.index.astype("datetime64[ns]")
    return s.asfreq("D").ffill()


def feats(a, p, late):
    """Row d = the print of day d. Known when trading for d (from 13:00 UTC of d-1): prints up to d-1, futures closes up to d-2, or d-1 after 20:00 UTC (late)."""
    f = pd.DataFrame({"y": a.diff() * 100})
    for k in (1, 2, 3, 7): f[f"d{k}"] = a.diff().shift(k) * 100
    for k in range(1 if late else 2, 10): f[f"r{k}"] = p.diff().shift(k).reindex(f.index) * 100
    for k in range(6): f[f"w{k}"] = (f.index.dayofweek == k) * 1.
    return f.dropna()


def walk(f, cols, lam=10., start=45):
    e, s = [], []
    for i in range(start, len(f)):
        tr = f.iloc[:i]; X = tr[cols]; mu, sd = X.mean(), X.std() + 1e-9; Z = ((X - mu) / sd).to_numpy(float); yb = tr.y.mean()
        H = np.linalg.solve(Z.T @ Z + lam * np.eye(len(cols)), Z.T); b = H @ (tr.y - yb); h = np.einsum("ij,ji->i", Z, H); res = (tr.y - yb - Z @ b) / np.maximum(1 - h, .3)
        e.append(yb + ((f.iloc[i][cols] - mu) / sd).to_numpy(float) @ b); s.append(np.sqrt((res[-60:] ** 2).mean()))
    return pd.DataFrame({"e": e, "s": s, "y": f.y.iloc[start:]}, index=f.index[start:])
