"""Last checks on HK and MY (a day of delay, a yearly 3% chance that a held name halves, best year), the mix of the three markets, the index with dividends, and the returns files."""
import sys, numpy as np, pandas as pd, warnings
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "round20/us_arb")); import yh; yh.H = H / "data/yh"
from feat import *; from learn import scores, picks, ybyy
from book import book, stats
warnings.filterwarnings("ignore"); f = lambda r: {k: round(float(v), 2) for k, v in stats(np.asarray(r)).items()}
for m, mn, kind, step, a0, Y0 in (("hk", 1e6, "ret", 20, 2012, 2010), ("my", 3e5, "rank", 40, 2007, 2005)):
    A = load(m); dt = pd.DatetimeIndex(A["dates"]); T = len(dt); dd, L = dead(A["c"]); C = ff(A["c"]); can = A["can"]; yr = np.asarray(dt.year); s0 = np.searchsorted(dt, pd.Timestamp(f"{Y0}-01-01")); res = {}
    lx = np.zeros_like(C); lx[1:] = C[1:] / C[:-1] - 1; rng = np.random.default_rng(3); hit = (rng.random(C.shape) < .03 / 250); C3 = C * np.cumprod(np.where(hit, .5, 1), 0)
    for off in range(0, step, 10):
        days = np.arange(260 + off, T - 2, step); F = facts(A, days, m); R = forward(A, days, dd, L); ok = (F["traded60"] > .85) & (F["value"] > mn) & can[days] & (A["raw"][days] >= (.1 if m == "my" else 0)); ok &= A["known"][days] if "known" in A else True
        S, _ = scores(F, np.where(ok, R, np.nan), ok & np.isfinite(R), yr[days], Y0, kind); P = picks(np.where(ok, S, np.nan), days, 20, 2.5)
        for tag, PP, CC in (("rule", P, C), ("one day later", {d + 1: p for d, p in P.items()}, C), ("five days later", {d + 5: p for d, p in P.items()}, C), ("3% a year of names halve", P, C3)): res.setdefault(tag, []).append(book(CC, can, A["buy"], A["sell"], PP, dd, L, s0)[0])
    for k, v in res.items(): print(m, kind, step, k, f(np.mean(v, 0)[yr >= a0]), flush=True)
N = {"sg": "only", "hk": "all", "my": "only"}; X = {m: pd.read_csv(H / f"data/chain_{m}_{u}.csv", index_col=0, parse_dates=True).ret for m, u in N.items()}; IX = {"sg": "ES3.SI", "hk": "2800.HK", "my": "^KLSE"}
for m, r in X.items():
    r.rename("ret").rename_axis("date").to_csv(H / f"returns_{m}_quality.csv"); y = ybyy(r.to_numpy(), r.index); i = yh.day(IX[m]).adj.reindex(r.index).ffill().pct_change().fillna(0); i = i.where(i.abs() < .2, 0); a = max(r.index[0], yh.day(IX[m]).index[0]); w = r[a:].resample("W").sum(), i[a:].resample("W").sum(); b = np.cov(w)[0, 1] / w[1].var(); al = w[0] - b * w[1]
    print(m, "chain", f(r), "without", y.idxmax(), f(r[r.index.year != y.idxmax()])["cagr"], "| index since", a.date(), f(i[a:]), "book same span", f(r[a:]), "beta", round(b, 2), "alpha % a year", round(5200 * al.mean(), 1), "t", round(al.mean() / al.std() * len(al)**.5, 1))
J = pd.DataFrame(X); W = J.resample("W").sum(min_count=1); print("weekly correlation"); print(W["2012":].corr().round(2).to_string()); Q = J["2012":].fillna(0).mean(axis=1); print("mix of the three from 2012", f(Q), ybyy(Q.to_numpy(), Q.index).round(0).astype(int).to_dict()); wk = W["2012":].mean(axis=1); print("weekly sharpe", round(float(wk.mean() / wk.std() * 52**.5), 2)); Q.rename("ret").rename_axis("date").to_csv(H / "returns_three_markets.csv")
