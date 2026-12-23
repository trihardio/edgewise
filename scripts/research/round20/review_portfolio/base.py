"""Reviewer's own panel, weights, chain and forward simulator. Imports nothing from portfolio/."""
from pathlib import Path
import json
import numpy as np, pandas as pd
R20 = Path(__file__).resolve().parent.parent; RES = R20.parent; LAB = R20 / "portfolio"
END = pd.Timestamp("2026-11-30")
FILES = dict(
    flow2=("cr", RES / "round19/review_flowbook/rebuilt_flow_grid10.csv"),
    flow1=("cr", RES / "round18/portfolio/cache/flow.parquet"),
    lean=("cr", R20 / "review_insider_crypto/returns_big_money_lean_average_rebuilt.csv"),
    vote=("id", R20 / "review_idx_improve/returns_rebuilt_idx_vote_book.csv"),
    nthree=("id", RES / "round19/review_ml_idx/returns_rebuilt_neural_three.csv"),
    engineA=("us", RES / "round19/review_us_leverage/data/A_like_for_like.csv"),
    filing=("us", R20 / "review_us_fundamentals/returns_filing_drift_corrected.csv"))
PLACE = {k: v[0] for k, v in FILES.items()}
SIX = ["flow2", "lean", "vote", "nthree", "engineA", "filing"]
ACC = dict(steady=(SIX, dict(cr=.35, id=.35, us=.40), 1.0),
           aggressive=(SIX, dict(cr=.50, id=.40, us=.40), 2.0),
           moonshot=(SIX[:5], dict(cr=.50, id=.40, us=.40), 2.25))
P3 = ("cr", "id", "us")


def usd_per_idr():
    d = pd.read_csv(RES / "round19/portfolio/data/ecb.csv", usecols=["CURRENCY", "TIME_PERIOD", "OBS_VALUE"])
    d = d.pivot(index="TIME_PERIOD", columns="CURRENCY", values="OBS_VALUE"); d.index = pd.to_datetime(d.index)
    return (d["USD"] / d["IDR"]).dropna()


def read(path):
    d = pd.read_parquet(path)[["ret"]].reset_index() if path.suffix == ".parquet" else pd.read_csv(path)
    day = pd.to_datetime(d.iloc[:, 0], utc=True, format="mixed").dt.tz_localize(None).dt.normalize()
    lr = np.log1p(d.iloc[:, 1].astype(float).fillna(0)).groupby(day.values).sum()
    return np.expm1(lr)


def panel(files=FILES):
    """Dollar returns on calendar days, NaN outside each book's own dates."""
    fx = usd_per_idr(); out = {}
    for k, (pl, f) in files.items():
        s = read(f); full = pd.date_range(s.index.min(), s.index.max()); s = s.reindex(full, fill_value=0.)
        if pl == "id":
            q = fx.reindex(full.union(fx.index)).ffill(); s = (1 + s) * (q / q.shift(1)).reindex(full).fillna(1.) - 1
        out[k] = s
    return pd.DataFrame(out).sort_index()


def risk(h):
    """Yearly volatility from days, correlation from 5-day sums cut by 30% then by half, volatility floor 8%."""
    vol = np.maximum(h.std().to_numpy() * np.sqrt(365), .08)
    c = h.rolling(5).sum().corr(min_periods=200).fillna(0).to_numpy() * .7 * .5
    np.fill_diagonal(c, 1.); return vol, c


def equal_risk(vol, c):
    """Coordinate descent on x'Cx/2 - sum(log x): every book gives the same risk."""
    n = len(vol); x = np.ones(n) / np.sqrt(c.sum())
    for _ in range(500):
        for i in range(n):
            b = c[i] @ x - x[i]; x[i] = (-b + np.sqrt(b * b + 4)) / 2
    w = x / vol; return w / w.sum()


def weights(R, day, menu, cap, size):
    """Only rows before `day` are read."""
    h = R.loc[: pd.Timestamp(day) - pd.Timedelta(days=1)]
    use = []
    for b in menu:
        if h[b].notna().sum() >= 364: use.append(b)
        elif b == "flow2" and h["flow1"].notna().sum() >= 364: use.append("flow1")
    w = pd.Series(equal_risk(*risk(h[use])), use); pl = w.index.map(PLACE)
    tgt = w.groupby(pl).sum(); fixed = {}                         # water-fill the places that go over their cap
    while True:
        free = [p for p in tgt.index if p not in fixed]
        if not free: break
        left = 1 - sum(fixed.values()); t = tgt[free] / tgt[free].sum() * left; over = [p for p in free if t[p] > cap[p] + 1e-12]
        if not over: fixed |= t.to_dict(); break
        fixed |= {p: cap[p] for p in over}
    w = w * pd.Series(pl.map(fixed).astype(float) / pl.map(tgt).astype(float), use)
    m = pd.Series(fixed).reindex(P3).fillna(0.); w[pl == "cr"] *= size; return w, m


def pots(X, w, m):
    pl = np.array([PLACE[b] for b in w.index])
    return np.column_stack([X[w.index].fillna(0).to_numpy() @ np.where(pl == p, w, 0) / m[p] if m[p] > 0 else np.zeros(len(X)) for p in P3])


def chain(R, menu, cap, size, years=range(2022, 2027), end=END, W=None, move=(.001, .005, .001)):
    out, prev = [], None; tot = 1.
    for y in years:
        a = pd.Timestamp(y, 1, 1); b = min(pd.Timestamp(y, 12, 31), end); w, m = W[y] if W else weights(R, a, menu, cap, size)
        X = R.loc[a:b]; e = np.cumprod(1 + np.maximum(pots(X, w, m), -1), axis=0) * m.to_numpy(); v = e.sum(1) + 1 - m.sum()
        cost = 0 if prev is None else float(np.abs(m.to_numpy() - prev) @ np.array(move))
        out.append(pd.Series(tot * (1 - cost) * v, X.index)); tot = out[-1].iloc[-1]; prev = e[-1] / v[-1]
    x = pd.concat(out); r = x.pct_change(); r.iloc[0] = x.iloc[0] - 1; return r


def stats(r):
    e = np.concatenate([[1.], np.cumprod(1 + r.to_numpy())]); y = (1 + r).groupby(r.index.year).prod() - 1
    return dict(yr=100 * (e[-1] ** (365 / len(r)) - 1), sharpe=r.mean() / r.std() * 365 ** .5, fall=100 * (1 - e / np.maximum.accumulate(e)).max(), years=(100 * y).round(1).tolist())


def show(s): return f"{s['yr']:.1f}% a year, Sharpe {s['sharpe']:.2f}, worst fall {s['fall']:.1f}%, years {s['years']}"
