"""Weekly Report Rank: the rolling chain as ONE account (each year's chosen shape, positions carried over New Year), its break tests, and the mix with the Report Vote Book."""
import numpy as np, pandas as pd
import book as B, state
from chain import chain
from final import acct
L = B.L; T, N = B.T, B.N; YR = B.IDX.year.to_numpy(); REP = state.RAW + ["p_ni4", "p_nittm", "p_dn", "p_bk", "age"]; ALL = REP + state.PX


def one(p, s, pick, off=0, full=False, **k):
    """pick: year -> 'score|K|keep|br|hi'; one sleeve whose K, keep and gate change each January."""
    t, j = p.t.to_numpy().astype(int), p.j.to_numpy().astype(int); M = np.full((T, N), np.nan, "float32"); M[t, j] = pd.Series(s).groupby(t).rank(ascending=False, method="first"); day = np.zeros(T, bool); day[np.unique(t[np.isfinite(s)])] = True
    Ks = np.full(T, 10); kp = np.full(T, 2); gt = np.zeros(T); hi = np.zeros(T, bool)
    for y, c in pick.items(): _, a, b, g, h = c.split("|"); m = YR == y; Ks[m], kp[m], gt[m], hi[m] = int(a), int(b[4:]), float(g[2:]), h == "hi"
    with np.errstate(invalid="ignore"):
        sc = np.where((M <= Ks[:, None]) & (np.asarray(L.m("br")) > gt)[:, None], -M, np.nan).astype("float32"); sc[hi[:, None] & ~(np.asarray(L.m("hi")) >= .8)] = np.nan; ex = (~(M <= (kp * Ks)[:, None]) & day[:, None]).astype("uint8")
    return L.run([L.sleeve(sc, ex, Ks)], start="2023-01-01", full=full, **k)


if __name__ == "__main__":
    p = pd.read_parquet(B.D / "state.parquet"); F = pd.read_parquet(B.D / "family5.parquet").astype("float64"); _, pk = chain(F, k=1); pick = {y: v[0] for y, v in pk.items()}; print("picked from all four scores, price-only included:", pick); assert all(c.startswith("report+price|") for c in pick.values())
    s = p["s_report+price"].to_numpy(float); r, t, o = one(p, s, pick, full=True); print(B.line("WEEKLY REPORT RANK, one account", r)); print("invested", round(o.inv.mean(), 2), "names", round(o.npos.mean(), 1), "turnover", round(o.turn.sum() / len(r) * 243, 1), "trades", len(t), "win", round(100 * (t.ret > 0).mean(), 1), "mean", round(100 * t.ret.mean(), 2), "median", round(100 * t.ret.median(), 2), "days held", round((t.tout - t.tin).mean()))
    for n, k in (("2x costs", dict(k=2.)), ("3x costs", dict(k=3.)), ("one session later", dict(lag=1)), ("three sessions later", dict(lag=3)), ("Rp 1 bn", dict(cap=1e9)), ("Rp 5 bn", dict(cap=5e9)), ("idle cash at 4%", dict(rate=.04 / 243))): print(B.line("  " + n, one(p, s, pick, **k)))
    y = r.index.year; print("without 2025:", round(100 * ((1 + r[y != 2025]).prod() ** (243 / (y != 2025).sum()) - 1), 1), "% a year"); top = t.sort_values("pnl", ascending=False); print("sum of profits", round(t.pnl.sum(), 2), "without best 5/10/20", [round(t.pnl.sum() - top.pnl[:n].sum(), 2) for n in (5, 10, 20)], [(L.COLS[int(j)][4:], round(100 * x)) for j, x in zip(top.j[:6], top.ret[:6])])
    ew = pd.Series(np.load(B.D / "ew.npy"), B.IDX).pct_change()["2023":]; b = r.cov(ew) / ew.var(); a = r - b * ew; print("beta to the average liquid stock", round(b, 2), "alpha a year", round(100 * a.mean() * 243, 1), "t", round(a.mean() / a.std() * len(a) ** .5, 2)); print(B.line("  average stock at the book's swings", ew * r.std() / ew.std()))
    out = []; pr = []
    for q in range(15):      # luck: the report facts of another liquid company that week, price facts right; the score refitted on them
        g = np.random.default_rng(q); z = p.copy(); n = len(z); u = g.random(n); o1 = np.lexsort((np.arange(n), z.t)); o2 = np.lexsort((u, z.t)); X = z[REP].to_numpy().copy(); X[o1] = X[o2]; z[REP] = X; out.append(L.st(one(z, state.score(z, ALL), pick)))
    d = pd.DataFrame(out); print("report facts of the wrong company, 15 draws: a year mean", round(d.cagr.mean(), 1), "best", d.cagr.max(), "| Sharpe mean", round(d.sh.mean(), 2), "best", d.sh.max(), "| fall mean", round(d.dd.mean(), 1))
    g = np.random.default_rng(9); d = pd.DataFrame([L.st(one(p, np.where(np.isfinite(s), g.random(len(s)), np.nan), pick)) for _ in range(20)]); print("random liquid stocks, same shape: a year mean", round(d.cagr.mean(), 1), "best", d.cagr.max())
    W = np.load(B.D / "W30.npy"); v = acct(W); x = pd.concat([r, v], axis=1).dropna(); print("correlation with the Report Vote Book", round(x.corr().iloc[0, 1], 2)); print(B.line("half and half", x.mean(axis=1)))
    pd.DataFrame({"date": r.index.date, "ret": r.to_numpy()}).to_csv(B.ME / "returns_weekly_report_rank.csv", index=False); t.to_parquet(B.D / "trades_final2.parquet")
    # other start days: final3.py
