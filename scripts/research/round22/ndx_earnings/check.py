"""Self-check: the plain rule (|signal| > 2, under $100m a day, $700m+) rebuilt for two years from the raw minute bars with loops, not with echo.py. Prints one trade in full."""
import sys; sys.dont_write_bytecode = True
import numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"; z = np.load(D / "pan.npz"); days = z["days"]; qqq = z["qqq"]; ys = np.load(D / "sym.npz")["ys"]; L_ = lambda n: np.load(D / f"{n}.npy", mmap_mode="r"); R, P, DV, MC = (L_("pan_" + c) for c in ("R", "P", "DV", "MC")); PI, PW = L_("peer_i"), L_("peer_w"); mon = days.astype("datetime64[M]").astype(int); ms = np.unique(mon); ev = pd.read_parquet(D / "ev.parquet"); id_ = {s: i for i, s in enumerate(ys) if s}; tot = []; shown = 0
for ym in [f"{y}-{m:02d}" for y in (2016, 2021) for m in (1, 2, 4, 5, 7, 8, 10, 11)]:
    m = pd.read_parquet(D / f"min3/{ym}.parquet"); m["s"] = m.s.astype(str); B = {k_: g.drop_duplicates("k").sort_values("k").set_index("k") for k_, g in m.groupby(["t", "s"])}
    for t in np.unique(m.t):
        Q = B.get((t, "QQQ")); a = np.searchsorted(ms, mon[t])
        if Q is None or 570 not in Q.index: continue
        r = np.array(R[t - 250:t], "f8"); rq = qqq[t - 250:t]
        def beta(q): x = np.clip(np.nan_to_num(r[:, q]), -.25, .25); return float(np.clip(.3 + .7 * np.cov(x, rq)[0, 1] / rq.var(ddof=1), 0, 3))
        def sd(q): return max(float(np.std(np.clip(np.nan_to_num(r[-60:, q]), -.25, .25), ddof=1)), .008)
        def before(g, a_, b_): h = g[(g.index >= a_) & (g.index <= b_)]; return h.close.iloc[-1] if len(h) else np.nan
        qc = before(Q, -485, -481) if (Q.index < 0).any() else Q.close[Q.index <= 959].iloc[-1] / (1 + qqq[t]); qp = before(Q, 420, 564); e = ev[ev.rd == t]; lead = {}
        for q, w in zip(e.q, e.when):
            g = B.get((t, ys[q]))
            if w == "M" or g is None or ((g.index >= 420) & (g.index <= 564)).sum() < 3: continue
            c = before(g, -485, -481); c = c if np.isfinite(c) else before(g, 950, 959) / (1 + R[t, q]); lead[q] = float(np.clip((before(g, 420, 564) / c - 1 - beta(q) * (qp / qc - 1)) / sd(q), -10, 10))
        known = set(e.q[e.when != "M"])
        if not lead: continue
        for q in np.flatnonzero(np.isin(PI[a], list(lead)).any(1)):
            if q in known or not (MC[t - 1, q] >= 7e8) or not (P[t - 1, q] >= 3): continue
            pr = [(int(p), float(w)) for p, w in zip(PI[a, q], PW[a, q]) if int(p) in lead and w >= .2 and np.isfinite(lead[int(p)])]; s = sum(w * lead[p] for p, w in pr)
            if abs(s) <= 2: continue
            dv = float(np.nanmedian(DV[t - 20:t, q])); g = B.get((t, ys[q]))
            if not 5e6 <= dv < 1e8 or g is None or 570 not in g.index or not ((g.index >= 950) & (g.index <= 959)).any() or (s < 0 and R[t - 1, q] <= -.10): continue
            o = g.open[570]; c = before(g, 950, 959); y = np.sign(s) * (c / o - 1 - beta(q) * (before(Q, 950, 959) / Q.open[570] - 1)); tot.append((t, ym[:4], y, s))
            if abs(s) > 4 and shown < 3 and t % 7 == 0: shown += 1; print("example", days[t], "trade", ys[q], "signal %.1f" % s, "| leaders", [(str(ys[p]), round(w, 2), round(lead[p], 1), str(ev[(ev.rd == t) & (ev.q == p)].et.iloc[0])[:16]) for p, w in pr], "| first print %.2f, last %.2f, result %+.2f%%" % (o, c, 100 * y))
d = pd.DataFrame(tot, columns="t y r s".split()); d = d[d.r.abs() < .5]
for y, g in d.groupby("y"): n = g.groupby("t").size(); b = (g.r - 10e-4).groupby(g.t).sum() * np.minimum(.1, 1 / n); print(y, "trades", len(g), "days", len(n), "mean %+.1f bps, book before the QQQ hedge's fee %+.2f%%" % (1e4 * g.r.mean(), 100 * b.sum()))
from echo import v, run, T, yr, R as R_                    # the same two years from the fast code
g = v[(v.spm.abs() > 2) & (v.dv < 1e8)]; g = g[~((g.spm < 0) & (np.array(R_)[g.t - 1, g.q] <= -.10))]
for y in (2016, 2021): h = g[(g.y == y) & np.isfinite(g.r_o30) & np.isin(days[g.t].astype("datetime64[M]").astype(int) % 12 + 1, (1, 2, 4, 5, 7, 8, 10, 11))]; print("echo.py", y, "trades", len(h), "days", h.t.nunique(), "mean %+.1f bps, book %+.2f%%" % (1e4 * (np.sign(h.spm) * h.r_o30).mean(), 100 * run(h, h.spm, px="r_o30", rt=10e-4, hc=0).sum()))
