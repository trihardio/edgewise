"""Strict version of the book: a correlation measure may be used only from the day Cboe published it (COR3M 1 July 2021, COR1M 18 July 2022), and the refit month is not special.
python check.py    rebuilds the claimed returns from scratch, tests for future data, replays the account day by day, and prints the table of refit months.
(Rewritten 2026-12-24 09:45: the lab's first agent overwrote the second agent's check.py by mistake. claim.py uses the definitions above the marker line.)"""
import sys
from final import *
rf = P.rf.loc["2010":]; s = P.spx.loc["2010":]
PUB = {"SC21": "1990-01-01", "SC63": "1990-01-01", "COR3M": "2021-07-01", "COR1M": "2022-07-18", "mean4": "2022-07-18"}      # the mean of four needs all four
line = lambda n, r: print(f"{n:44s} CAGR {K.cag(r):.1f} Sharpe {sr(r - rf.reindex(r.index)):.2f} | 2019+ {K.cag(r['2019':]):.1f} / {sr((r - rf)['2019':].dropna()):.2f} | dd {st(r)['dd']} worst {r.min()*100:.1f}")
def alpha(e, x):
    A = np.c_[np.ones(len(e)), x]; b, *_ = np.linalg.lstsq(A, e, rcond=None); u = e - A @ b; return round(b[0] * 25200, 1), round(b[0] / (u.std() / len(e) ** .5), 2)
cols, WW, XX, ix = versions(); META = np.array([c[1] for c in cols])
def roll(m, share=.02):
    """Refit on the first of month m each year, from days before that date only; the choice runs a year. Start: the refit in force on 1 January 2010."""
    w = np.zeros(len(ix)); d0 = [pd.Timestamp(y, m, 1) for y in range(2009, 2028)]
    for a, b in zip(d0, d0[1:]):
        i, j = ix.searchsorted(a), ix.searchsorted(b)
        if i >= len(ix): break
        ok = np.isin(META, [k for k, v in PUB.items() if pd.Timestamp(v) <= a]); p = XX[:, :i]; q = np.where((p != 0).sum(1) > 60, p.mean(1) / np.maximum(p.std(1), 1e-9), -9); q[~ok] = -99
        w[i:j] = WW[np.argsort(-q)[:int(ok.sum() * share)]][:, i:j].mean(0)
    return (-pd.Series(w, ix).loc["2010":]).clip(lower=0)
if len(sys.argv) == 1:
    months = {m: roll(m) for m in range(1, 13)}; G = (sum(months.values()) / 12 * 10).round() / 10; r = K.etf(G, .5); line("rebuilt, twelve refit months", r); print(yr(r))
    for m, g in months.items(): line(f"  refit in month {m}", K.etf(g, .5))
    f = pd.read_csv(H / "data/returns_before_dividend_fix.csv", index_col=0, parse_dates=True).ret; print("against the file before the dividend fix: CAGR", round(K.cag(f), 2), "correlation", round(r.corr(f), 4), "largest gap", round(float((r - f).abs().max()), 5))
    # account by hand
    sv = K.A.SVXY; bill = P.rf.copy(); days = list(P.index); a = days.index(pd.Timestamp("2012-01-03")); held = 0.; o = []
    for i in range(a, len(days)):
        t = days[i]; x = held * (sv[t] / sv[days[i - 1]] - 1) + (1 - held) * bill[t]; w = G.get(days[i - 1], 0) * (.5 if t < pd.Timestamp("2018-02-28") else 1.); o.append((1 + x) * (1 - abs(w - held) * .0005) - 1); held = w
    o = pd.Series(o, days[a:])["2012-02":]; print("account by hand", round(K.cag(o), 2), "formula", round(K.cag(r["2012-02":]), 2), "correlation", round(o.corr(r["2012-02":]), 4)); assert abs(K.cag(o) - K.cag(r["2012-02":])) < .3
    # future data: replace everything after a date by noise
    cut = pd.Timestamp("2022-12-30"); k = P.index > cut
    for c in ("VIX",) + C + ("vx",): P.loc[k, c] = P[c].dropna().sample(int(k.sum()), replace=True, random_state=1).to_numpy()
    for w in WIN:
        RV[w] = rk(P.VIX, w)
        for c in C: RC[(c, w)] = rk(P[c], w)
        RC[("mean4", w)] = sum(RC[(c, w)] for c in C) / 4
    cols, WW, XX, ix = versions(); d = (roll(1) - months[1]).abs(); assert d[:cut].max() < 1e-6 < d[cut:].max(); print("no future data: weights up to", cut.date(), "do not change when all later data is noise")
