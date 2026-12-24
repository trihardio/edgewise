"""Break tests on the own rebuild. `tests.py lab` first turns the lab's fact table into the own engine's shape and runs rb.py's path on it."""
import json, sys, pickle, numpy as np, pandas as pd
import rb as B
W, JAN, T = B.W, B.JAN, B.T; s0 = JAN[2023]; LAB = W.parent / "idx_reports/data"


def run(e, S, name, k=30, full=False):
    fam = B.family(e, S); pick = B.choose(fam, k); G = B.target(fam, pick); r, led, x = B.account(G); B.stat(r, name=name); return (r, led, G, fam, pick) if full else r


def data(src="ev"): return pd.read_parquet(W / f"data/{src}_scored.parquet"), json.load(open(W / "data/facts.json"))


part = sys.argv[1]; e, f = data(); S = e[["s_fund", "s_all", "s_ens"]].to_numpy()
if part == "lab":
    x = pd.read_parquet(LAB / "model3.parquet"); p = [c for c in x if c.startswith("r_s_")]; J = {c: j for j, c in enumerate(B.COLS)}; x["j"] = x.code.map(J); x["t"] = B.IX.searchsorted(x.time.dt.normalize().to_numpy(), side="right") - 1; x = x.sort_values(["t", "time"]).reset_index(drop=True)
    m = x.merge(e[["code", "year", "per", "s_fund", "s_all", "s_ens", "y40", "g_ni", "ey", "roe", "time"]], on=["code", "year", "per"], suffixes=("", "_me")); print("lab reports", len(x), "mine", len(e), "both", len(m), "correlation of scores", round(m.r_s_fund.corr(m.s_fund_me), 3), round(m.r_s_all.corr(m.s_all_me), 3), "x40", round(m.x40.corr(m.y40), 4), "g_np", round(m.g_np.corr(m.g_ni), 4), "roe", round(m.roe.corr(m.roe_me, method="spearman"), 4), "same time", (m.time == m.time_me).mean() if "time_me" in m else "")
    L = np.c_[x.r_s_fund, x.r_s_all, B.pct_past(x[["r_s_fund", "r_s_all"]].mean(axis=1, skipna=False).to_numpy(), x.t.to_numpy())[:, 0]]; r, led, *_ = run(x, L, "LAB scores, own rules and account", full=True); a = pd.read_csv(LAB.parent / "returns_report_vote_book.csv").ret.to_numpy(); own = pd.read_csv(W / "returns_rebuilt_report_vote_book.csv").ret.to_numpy(); print("days", len(a), len(r), "daily correlation lab~own engine", round(np.corrcoef(a, r[-len(a):])[0, 1], 3), "lab~full rebuild", round(np.corrcoef(a, own[-len(a):])[0, 1], 3))
if part == "luck":
    wk = e.time.dt.to_period("W").astype(str); out = []
    for q in range(int(sys.argv[2]), int(sys.argv[3])):
        g = np.random.default_rng(q); i = np.arange(len(e)); p = pd.Series(i).groupby(wk.to_numpy()).transform(lambda s: g.permutation(s.to_numpy())).to_numpy(); out.append(B.stat(run(e, S[p], f"wrong company {q}")))
    print("mean", np.round(np.mean(out, 0), 2), "best", np.round(np.max(out, 0), 2))
if part == "price":
    P = B.scores(e, f["price"], []); run(e, np.repeat(P[:, :1], 3, 1), "price and filing facts only, no report facts"); g = B.scores(e, f["fund"], f["price"]); run(e, np.repeat(g[:, :1], 3, 1), "report facts only"); one = np.where(np.isfinite(S), 1., np.nan); rd = np.random.default_rng(1).random(len(e)) * .01
    run(e, one + rd[:, None], "every report passes, order random")
if part == "drop":
    run(e[e.n == 1].reset_index(drop=True), S[(e.n == 1).to_numpy()], "reports with one upload only")
    for ban in (["WIFI"], ["JARR"], ["WIFI", "JARR", "PANI", "WIIM"]): k = ~e.code.isin(ban); run(e[k].reset_index(drop=True), S[k.to_numpy()], "never " + " ".join(ban))
    for k in (1, 10, 100): run(e, S, f"best {k} rules", k)
if part == "acct":
    G = np.load(W / "data/ev_G.npy")
    for b in (.0025, .005, .02): B.stat(B.account(G, band=b)[0], name=f"band {b}")
    B.stat(B.account(G, lag=1)[0], name="one session later"); B.stat(B.account(G, cap=1e9)[0], name="Rp 1 bn"); B.stat(B.account(G, cap=5e9)[0], name="Rp 5 bn"); B.stat(B.account(G, idle=.04)[0], name="idle cash 4%"); r, led, x = B.account(G); B.stat(r, name="base")
    y = B.IX[s0:].year; print("without 2025", round(100 * (np.prod(1 + r[y != 2025]) ** (242 / (y != 2025).sum()) - 1), 1)); b = B.EW[s0:] / B.EW[s0 - 1:-1] - 1; be = np.cov(r, b)[0, 1] / b.var(); a = r - be * b; print("beta", round(be, 2), "alpha", round(100 * a.mean() * 242, 1), "t", round(a.mean() / a.std() * len(a) ** .5, 2)); c = pd.read_csv(LAB.parent / "returns_report_vote_book.csv").ret
    q = np.sort(led.got / led.paid - 1)[::-1]; print("trades", len(q), "median", np.median(q), "top", q[:5]); print("sold at a stale price: held names whose series ended", [(o, B.IX[min(t1, T - 1)].date()) for o, t1 in zip(led.code, led.t1) if np.where(B.TR[:, list(B.COLS).index(o)])[0][-1] < min(t1, T - 1) - 5])
if part == "dead":
    last = {c: np.where(B.TR[:, j])[0][-1] if B.TR[:, j].any() else -1 for j, c in enumerate(B.COLS)}; l = pd.read_parquet(LAB / "list.parquet"); l = l[l.name.str.lower() == "instance.zip"]; lf = l.groupby("code").time.max(); u = pd.read_parquet(W / "data/ev.parquet"); lq = u[u.v20 >= 1.5e9].groupby("code").time.max()
    for c, i in sorted(last.items(), key=lambda q: q[1]):
        if 900 < i < T - 60: print(c, B.IX[i].date(), "last report", str(lf.get(c))[:10], "last liquid report", str(lq.get(c))[:10], end=" | ")
    g = lf[lf < "2025-01-01"]; print("\nstopped filing", {c: (str(t)[:10], str(B.IX[last[c]].date()), str(lq.get(c))[:10]) for c, t in g.items()})
    a = pd.read_parquet(LAB / "ann_times.parquet"); d = (a["inst"] - a["ann"]).dt.total_seconds() / 60; print("file time minus notice time, minutes", d.quantile([.01, .05, .25, .5, .75, .95]).round(1).to_dict(), "file before notice", round((d < 0).mean(), 3)); fl = d < -60 * 6; print("file 6h or more before its notice", round(fl.mean(), 4))
if part == "hole":
    l = pd.read_parquet(LAB / "list.parquet"); have = set(l.code); ev = pd.read_parquet(W / "data/ev.parquet"); lastrep = pd.DataFrame(np.nan, range(T), range(len(B.COLS))); a = lastrep.to_numpy().copy(); a[ev.t, ev.j] = 1; cov = pd.DataFrame(a).ffill(limit=150).to_numpy() == 1
    U = (np.nan_to_num(B.V) >= 1.5e9) & (np.nan_to_num(B.R) >= 60) & B.TR
    for y in range(2021, 2027):
        q = slice(JAN[y], min(JAN[y + 1], T)); u, c = U[q], cov[q]; no = np.array([x not in have for x in B.COLS]); days = u.sum(); print(y, "liquid stock-days", days, "names never in the list", f"{100 * u[:, no].sum() / days:.2f}%", [B.COLS[j] for j in np.where(no & (u.sum(0) > 20))[0]][:12], "no report read in 150 sessions", f"{100 * (u & ~c).sum() / days:.1f}%")
        s = [t for t in range(JAN[y], min(JAN[y + 1], T - 41), 5)]; g = {}
        for k, m in (("covered", cov), ("not covered", ~cov)):
            v = np.concatenate([(B.C[t + 41] / np.where(B.O[t + 1] > 0, B.O[t + 1], np.nan) - 1)[U[t] & m[t]] for t in s]); g[k] = (len(v), round(100 * np.nanmean(np.clip(v, -.9, 1.5)), 1))
        print("    next 40 sessions", g)
if part == "names":
    G = np.load(W / "data/ev_G.npy"); r, led, x = B.account(G); led["pnl"] = (led.got - led.paid) / 1e8; led = led.sort_values("pnl", ascending=False); c = list(B.COLS)
    for o in led.head(5).itertuples():
        j = c.index(o.code); print(o.code, "in", B.IX[o.t0].date(), "price", B.R[o.t0, j], "out", B.IX[min(o.t1, T - 1)].date(), B.R[min(o.t1, T - 1), j], "paid Rp m", round(o.paid / 1e6, 1), "ret", round(o.got / o.paid - 1, 2), "biggest weight", round(float(G[o.t0:min(o.t1, T), j].max()), 3), "value a day at entry Rp bn", round(float(B.V[o.t0, j]) / 1e9, 1))
        q = e[(e.code == o.code) & (e.t >= o.t0 - 45) & (e.t <= o.t1)]; print("   reports", [(str(a)[:16], p, y, round(s, 2), round(b, 2)) for a, p, y, s, b in zip(q.time, q.per, q.year, q.s_fund, q.s_all)][:5])
    print("open positions at the end", int((led.t1 == T).sum())); b = [int(B.IX[a].year) for a in led.t0]; print("profit by entry year", led.pnl.groupby(np.array(b)).sum().round(2).to_dict(), "months with entries", len({(B.IX[a].year, B.IX[a].month) for a in led.t0}))
    print("reports scored since 2023 whose file came over a week after the notice", end=" "); a = pd.read_parquet(LAB / "ann_times.parquet"); m = e.merge(a.rename(columns={"y": "year", "p": "per", "c": "code"}), on=["code", "year", "per"]); d = (m.time - m.ann).dt.total_seconds() / 86400; print(len(m), round((d > 7).mean(), 3), "file before notice by over 1 h", int((d < -1 / 24).sum()), "same session or later", round((d >= -1 / 24).mean(), 4), "median hours", round(24 * d.median(), 2))
if part == "cap":
    G = np.load(W / "data/ev_G.npy")
    for m in (.05, .1, .15, .2): B.stat(B.account(np.minimum(G, m))[0], name=f"no name above {m:.0%} of the account")
    r = B.C[1:] / np.where(B.C[:-1] > 0, B.C[:-1], np.nan) - 1; r = np.vstack([np.zeros((1, r.shape[1])), np.nan_to_num(np.clip(r, -.35, .35))]); U = np.nan_to_num(B.V) >= 1e9; P = np.vstack([U[:1], U[:-1]])
    B.stat(np.where(U, r, 0).sum(1)[s0:] / U.sum(1)[s0:], name="average liquid stock, list of the SAME evening"); B.stat(np.where(P, r, 0).sum(1)[s0:] / P.sum(1)[s0:], name="average liquid stock, list of the evening before")
    out = []; T0 = s0
    for off in range(20):
        eq = np.ones(T - s0); 
        for a in range(s0 - off, T, 20): b = min(a + 20, T - 1); j = np.where(U[a - 1])[0]; q = B.C[a:b + 1, j] / B.C[a - 1, j]; lo = max(a, s0); eq[lo - s0:b + 1 - s0] = (q.mean(1))[lo - a:] * (eq[lo - s0 - 1] if lo > s0 else 1) / (q.mean(1)[lo - a - 1] if lo > a else 1)
        out.append(np.r_[eq[0] - 1, eq[1:] / eq[:-1] - 1])
    B.stat(np.mean(out, 0), name="average liquid stock, bought and held 20 sessions")
    u = pd.read_parquet(W / "data/ev.parquet"); print("reports used since 2023 of all liquid", len(e[e.t >= s0]))
    x = [B.stat(B.account(np.where(np.arange(T)[:, None] >= 0, G, 0), a=s0 + k)[0], a=s0 + k, name=f"account opened {k} sessions later") for k in (10, 60, 120)]
if part == "vary":
    x = B.IX.searchsorted(pd.Timestamp("2025-06-30")); c = e[e.t <= x].copy(); c.loc[c.t + 40 > x, "y40"] = np.nan; print("cut at 2025-06-30, largest change of a score", np.nanmax(np.abs(B.scores(c, f["fund"], f["price"]) - S[:len(c)])))
    for p in (10., 1000.): run(e, B.scores(e, f["fund"], f["price"], pen=p), f"ridge penalty {p:.0f}")
    g = np.random.default_rng(0)
    for q in range(6): F = list(g.permutation(f["fund"])[:26]); run(e, B.scores(e, F, f["price"]), f"random half of the report facts {q}")
