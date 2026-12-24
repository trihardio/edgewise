"""Reviewer's own code: panel, weights, chain, forward paths. Imports nothing from the lab."""
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; RS = H.parents[1]; R19, R20, R21 = (RS / f"round{k}" for k in (19, 20, 21)); END = pd.Timestamp("2026-11-30")
V21 = R21 / "review_vetoes"
F = dict(flow2=R19/"review_flowbook/rebuilt_flow_grid10.csv", flow1=RS/"round18/portfolio/cache/flow.parquet", lean=R20/"review_insider_crypto/returns_big_money_lean_average_rebuilt.csv",
         flowlist=R21/"vetoes/returns_flow_v2_with_do_not_hold_list.csv", leanlist=R21/"vetoes/returns_big_money_lean_with_do_not_hold_list.csv",
         vote=R20/"review_idx_improve/returns_rebuilt_idx_vote_book.csv", nthree=R19/"review_ml_idx/returns_rebuilt_neural_three.csv", engineA=R19/"review_us_leverage/data/A_like_for_like.csv",
         filing=R20/"review_us_fundamentals/returns_filing_drift_corrected.csv", fast=R21/"review_filing_drift_2/returns_fast_corrected.csv", fasth=R21/"review_filing_drift_2/returns_fast_hedged_corrected.csv")
PLACE = dict(flow2="cr", flow1="cr", lean="cr", flowlist="cr", leanlist="cr", flowv="cr", leanv="cr", vote="id", nthree="id", engineA="us", filing="us", fast="us", fasth="us")


def fx():
    d = pd.read_csv(R19 / "portfolio/data/ecb.csv", usecols=["CURRENCY", "TIME_PERIOD", "OBS_VALUE"]); p = d.pivot(index="TIME_PERIOD", columns="CURRENCY", values="OBS_VALUE"); p.index = pd.to_datetime(p.index)
    x = p["USD"] / p["IDR"]; return x.reindex(pd.date_range(x.index[0], "2026-12-23")).ffill()


def one(path):
    d = pd.read_parquet(path)[["ret"]].reset_index() if path.suffix == ".parquet" else pd.read_csv(path)
    s = pd.Series(d.iloc[:, 1].to_numpy(float), pd.to_datetime(d.iloc[:, 0], utc=True, format="mixed").dt.tz_localize(None).dt.normalize()).fillna(0)
    s = s.groupby(level=0).apply(lambda v: np.prod(1 + v) - 1); return s.reindex(pd.date_range(s.index[0], s.index[-1])).fillna(0.)


def panel():
    x = fx().pct_change(); o = {}
    for n, p in F.items():
        s = one(p); o[n] = (1 + s) * (1 + x.reindex(s.index).fillna(0)) - 1 if PLACE[n] == "id" else s
    for new, old, lst in (("flowv", "flow2", "flowlist"), ("leanv", "lean", "leanlist")): a = o[lst]; o[new] = pd.concat([o[old].loc[:a.index[0] - pd.Timedelta(days=1)], a])
    return pd.DataFrame(o).sort_index()


def stats(r):
    e = np.concatenate([[1.], np.cumprod(1 + r.to_numpy())]); y = (1 + r).groupby(r.index.year).prod() - 1
    return dict(yr=round(100 * (e[-1] ** (365 / len(r)) - 1), 1), sr=round(r.mean() / r.std() * 365 ** .5, 2), dd=round(100 * (1 - e / np.maximum.accumulate(e)).max(), 1), years=" ".join(f"{100*v:+.0f}" for v in y))


def riskpar(C):                       # equal risk by cyclic coordinate descent (another method than the lab's)
    n = len(C); w = 1 / np.sqrt(np.diag(C))
    for _ in range(500):
        for i in range(n): b = C[i] @ w - C[i, i] * w[i]; w[i] = (-b + np.sqrt(b * b + 4 * C[i, i] / n)) / (2 * C[i, i])
    return w / w.sum()


def weights(R, year, menu, cap, fc, fu):
    h = R.loc[:f"{year-1}-12-31"]; ns = []
    for n in menu:
        for c in (n, {"flowv": "flow1", "flow2": "flow1"}.get(n)):
            if c and h[c].notna().sum() >= 364: ns.append(c); break
    h = h[ns]; s = np.maximum(h.std() * 365 ** .5, .08); K = h.rolling(5).sum().corr(min_periods=200).fillna(0).to_numpy() * .7 * .5; np.fill_diagonal(K, 1.); w = pd.Series(riskpar(K * np.outer(s, s)), ns); pl = pd.Series({n: PLACE[n] for n in ns})
    for _ in range(100):
        m = w.groupby(pl).sum(); over = [p for p in m.index if m[p] > cap[p] + 1e-9]
        for p in over: w[pl == p] *= cap[p] / m[p]
        free = pl.map(lambda p: w[pl == p].sum() < cap[p] - 1e-9)
        if w.sum() > 1 - 1e-6 or not free.any(): break
        w[free] *= 1 + (1 - w.sum()) / w[free].sum()
    m = w.groupby(pl).sum().reindex(["cr", "id", "us"]).fillna(0.); w = w * pl.map(dict(cr=fc, id=1., us=fu)); return w, m


def pot(R, w, m, fu, fin=.055):
    X = R[w.index].fillna(0); return pd.DataFrame({p: (X[[n for n in w.index if PLACE[n] == p]] @ w[[n for n in w.index if PLACE[n] == p]]) / m[p] if m[p] > 0 else 0. for p in m.index}, R.index) - np.array([0, 0, (fu - 1) * fin / 365])


def run(R, menu, cap, fc, fu, years=range(2022, 2027), W=None):
    v, cur, prev = [], 1., None
    for y in years:
        w, m = (W or weights)(R, y, menu, cap, fc, fu); P = pot(R, w, m, fu).loc[f"{y}-01-01":min(pd.Timestamp(f"{y}-12-31"), END)]; e = (1 + P).cumprod() * m; t = e.sum(axis=1) + 1 - m.sum()
        fee = 0 if prev is None else ((m - prev).abs() * [.001, .005, .001]).sum(); v.append(cur * (1 - fee) * t); cur = v[-1].iloc[-1]; prev = e.iloc[-1] / t.iloc[-1]
    v = pd.concat(v); return (v / v.shift(1).fillna(1.) - 1)


F6 = ["flowv", "leanv", "vote", "nthree", "engineA", "fasth"]; O6 = ["flow2", "lean", "vote", "nthree", "engineA", "filing"]; C35, C40 = dict(cr=.35, id=.35, us=.4), dict(cr=.5, id=.4, us=.4)
ACC = dict(steady=(F6, C35, 1., 1.), aggressive=(F6, C40, 2., 1.), moonshot=(F6, C40, 2.25, 1.5)); OLD = dict(steady=(O6, C35, 1., 1.), aggressive=(O6, C40, 2., 1.), moonshot=(O6[:5], C40, 2.25, 1.))
