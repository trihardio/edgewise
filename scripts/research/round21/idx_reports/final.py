"""Report Vote Book: each January the 30 best rules of family 4 (Sharpe on earlier days) vote; one account holds the average of what they hold. Real lots,
ticks, fees, volume limit and price-limit locks (round 20's engine with the quoted price put right). Writes returns_report_vote_book.csv and the break tests."""
import sys
import numpy as np, pandas as pd
import book as B
from chain import chain
from design4 import ev
L = B.L; T, N, YR = B.T, B.N, B.L.YR; S0 = "2023-01-01"


def votes(e, pick, first=2023, tag=""):
    """Average holdings of the chosen rules, weights known at each close."""
    use = {}
    for y, names in pick.items():
        for c in names: use.setdefault(c, []).append(y)
    W = np.zeros((T, N), "float32")
    for c, ys in use.items():
        n, tr, x, K, fr = c.split("|"); q = float(n[-3:]); v = e["r_s_" + n[:-3]].to_numpy(); s = B.grid(e, np.where(v >= q, v, np.nan), int(fr[5:])); ex = (np.nan_to_num(B.grid(e, np.where(v >= q, 0., 1.))) > 0).astype("uint8")
        if tr == "hi": s[~(np.asarray(L.m("hi")) >= .85)] = np.nan
        ws = np.where(np.isin(YR, ys), 1 / len(pick[ys[0]]), 0.); L.run([L.sleeve(s, ex, int(K), trail=.25 if x == "tn" else 0., tcap=250)], start="2021-01-04", wout=W, wscale=ws)
    return W


def acct(W, **k): return L.run([], start=S0, W=W, **{**dict(band=.01, minw=.005), **k})


if __name__ == "__main__":
    e = ev(); F = pd.read_parquet(B.D / "family4.parquet").astype("float64"); r30, p30 = chain(F, k=30); W = votes(e, p30); np.save(B.D / "W30.npy", W); r, t, o = acct(W, full=True)
    print(B.line("30 separate accounts (chain)", r30)); print(B.line("REPORT VOTE BOOK", r)); print("invested", round((o.inv).mean(), 2), "names", round(o.npos.mean(), 1), "turnover a year", round(o.turn.sum() / len(r) * 243, 1), "trades", len(t), "win", round(100 * (t.ret > 0).mean(), 1), "mean", round(100 * t.ret.mean(), 2), "median", round(100 * t.ret.median(), 2))
    for n, k in (("2x costs", dict(k=2.)), ("3x costs", dict(k=3.)), ("one session later", dict(lag=1)), ("three sessions later", dict(lag=3)), ("Rp 1 bn", dict(cap=1e9)), ("Rp 5 bn", dict(cap=5e9)), ("band 2%, names from 1%", dict(band=.02, minw=.01)), ("band 0.5%", dict(band=.005)), ("idle cash at 4%", dict(rate=.04 / 243))): print(B.line("  " + n, acct(W, **k)))
    y = r.index.year; print("without its best year", round(100 * ((1 + r[y != 2025]).prod() ** (243 / (y != 2025).sum()) - 1), 1), "% a year; first year with full report history 2023")
    top = t.sort_values("pnl", ascending=False); print("sum of trade profits", round(t.pnl.sum(), 2), "without best 5/10/20", [round(t.pnl.sum() - top.pnl[:n].sum(), 2) for n in (5, 10, 20)], "best names", [(B.L.COLS[int(j)][4:], round(100 * x)) for j, x in zip(top.j[:6], top.ret[:6])])
    ew = pd.Series(np.load(B.D / "ew.npy"), B.IDX).pct_change()[S0:]; X = pd.Series(np.asarray(L.m("X"), float), B.IDX).pct_change()[S0:]
    for n, b in (("average liquid stock (no cost)", ew), ("IHSG", X)):
        beta = r.cov(b) / b.var(); a = r - beta * b; print(B.line("  " + n, b), "| book beta", round(beta, 2), "correlation", round(r.corr(b), 2), "alpha a year", round(100 * a.mean() * 243, 1), "t", round(a.mean() / a.std() * len(a) ** .5, 2)); print(B.line(f"    held at the book's swings", b * r.std() / b.std()))
    for n, pk in (("all 324 rules, no choice", {y: list(F.columns) for y in range(2023, 2027)}), ("2027 pick", None)):
        if pk is None:
            s = F.mean() / F.std(); print("2027 pick:", s.sort_values(ascending=False).index[:12].tolist()); continue
        print(B.line(n, acct(votes(e, pk))))
    q = np.random.default_rng(0); m = r.to_numpy(); bl = np.array([np.concatenate([m[i:i + 21] for i in q.integers(0, len(m) - 21, 12)]) for _ in range(4000)]); eq = np.cumprod(1 + bl, 1); print("a year by blocks of a month: median", round(100 * np.median(eq[:, -1] - 1), 1), "5th", round(100 * np.quantile(eq[:, -1] - 1, .05), 1), "losing year", round((eq[:, -1] < 1).mean(), 2), "down half", round(((eq / np.maximum.accumulate(eq, 1)).min(1) < .5).mean(), 3))
    pd.DataFrame({"date": r.index.date, "ret": r.to_numpy()}).to_csv(B.ME / "returns_report_vote_book.csv", index=False); t.to_parquet(B.D / "trades_final.parquet")
