"""Insider Scorecard: old table against the one with the dead in, both refitted on the same random four fifths of the companies, 12 times, so that the luck of one fit does not decide."""
from fdlib import *
import re
src = (ME / "ins_run.py").read_text(encoding="utf-8").split('print("== counts')[0].split("import duckdb\n", 1)[1]; exec(src)     # V12, bk, tab, xo, xn
y0 = np.array([np.flatnonzero(yr == y)[0] for y in range(2013, 2027)]); out = []
for nm, x in (("old", xo), ("new", xn)):
    R = panel() if nm == "old" else paths("new"); F = np.load(W / f"insF_{nm}.npy").astype("f8")
    for sd in range(12):
        keep = np.random.default_rng(sd).random(N) < .8; q = x.copy()
        for h in (3, 5, 10):
            t = (x[f"a{h}"].clip(-.3, .5) - 2 * x.cA).values; o = np.full(len(x), np.nan); xh = x[f"x{h}"].values; j = x.j.values
            for Y, s in zip(range(2013, 2027), y0): tr = (xh < s) & (xh > 0) & np.isfinite(t) & keep[j]; te = (x.y == Y).values; mu, sg = F[tr].mean(0), F[tr].std(0) + 1e-9; Z = (F[tr] - mu) / sg; b = np.linalg.solve(Z.T @ Z + .02 * len(Z) * np.eye(Z.shape[1]), Z.T @ (t[tr] - t[tr].mean())); pt = np.sort(Z @ b); o[te] = np.searchsorted(pt, (F[te] - mu) / sg @ b) / len(pt)
            q[f"q{h}"] = o
        r = bk(R, q); a, b = stats(r, **K13), stats(r, **K24); out.append((nm, sd, a["cagr"], a["sharpe"], a["dd"], b["cagr"], b["sharpe"]))
    del R
d = pd.DataFrame(out, columns="table draw cagr sharpe dd w_cagr w_sharpe".split()); print(d.groupby("table")[["cagr", "sharpe", "dd", "w_cagr", "w_sharpe"]].agg(["mean", "min", "max"]).round(2).T.to_string()); p = d.pivot(index="draw", columns="table"); print("new less old, same draws: 2013-26 %.1f points (new better in %d of 12), window %.1f (%d of 12)" % ((p.cagr.new - p.cagr.old).mean(), (p.cagr.new > p.cagr.old).sum(), (p.w_cagr.new - p.w_cagr.old).mean(), (p.w_cagr.new > p.w_cagr.old).sum()))
