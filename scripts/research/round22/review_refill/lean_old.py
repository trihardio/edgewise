"""Big Money Lean of round 20, bare and with round 21's do-not-hold list (in the round 21 accounts). Its reviewer's pnl() sets every coin back to its wished weight each
day and pays only for changes of the wish. Here the coins drift and every trade back to the wish is paid; and the same with a small band, as a careful trader would do it."""
import sys

sys.dont_write_bytecode = True
from common import *

VT = RS / "round21/vetoes"
sys.path[:0] = [str(VT), str(RS / "round20/review_insider_crypto")]
import coin_books as CB
import r2_lean as r2

SIDE = .0015


def account(W, r, f, can, cost=SIDE, band=0., drift=True):
    h, E, out, turn = np.zeros(W.shape[1]), 1., np.zeros(len(W)), np.zeros(len(W))
    for t in range(len(W)):
        d = W[t] - h
        if band:
            d = np.where((np.abs(d) > band) | (W[t] == 0), d, 0)
        n = h + d
        g = (n * r[t]).sum() - (n * f[t]).sum() - np.abs(d).sum() * cost
        out[t], turn[t] = g, np.abs(d).sum()
        h = n * (1 + r[t]) / (1 + g) if drift else n
    return out, turn


D, names, W, lag, f0 = CB.BOOKS["lean"]()
r, fu, can = r2.returns()
days = pd.DatetimeIndex(D)
F = pd.read_parquet(VT / "data/coin_flags.parquet")
KS = {"mission": ["team", "borrow", "unlock14d3"], "team30+borrow+unl30": ["team30", "borrow", "unlock30d5"], "borrow+unlock": ["borrow", "unlock30d5"], "borrow50+unlock3": ["borrow50", "unlock30d3"],
      "borrow200+unlock10": ["borrow200", "unlock30d10"], "borrow+unlock60": ["borrow", "unlock60d10"], "b+u+watch": ["borrow", "unlock30d5", "binance watch list", "delist notice"]}
pos = {}
for i, n in enumerate(names):
    pos.setdefault(CB.bare(n), []).append(i)


def mask(ks):
    M = np.zeros(W.shape, bool)
    for q in F[F.kind.isin(ks)].itertuples():
        if q.d0 < days[0]:
            continue
        a = days.searchsorted(q.d0) + lag
        for j in pos.get(q.coin, ()):
            M[a:a + int(q.n), j] = True
    return M


BW = {k: CB.ban(W, mask(v), True) for k, v in KS.items()}
csv = read(VT / "returns_big_money_lean_with_do_not_hold_list.csv")
base = pd.Series(r2.pnl(W, r, fu, SIDE)[0], days)
R = {k: pd.Series(r2.pnl(w, r, fu, SIDE)[0], days) for k, w in BW.items()}
sig = csv.copy()
sig.index = sig.index - pd.Timedelta(days=1)            # the file is dated by the day the money is earned
WY, said = W.copy(), {}
for y in (2024, 2025, 2026):
    g = {k: float((x[str(y)] - sig[str(y)]).abs().max()) for k, x in R.items()}
    k = min(g, key=g.get)
    said[y] = (k, round(g[k], 9))
    m = days.year == y
    WY[m] = BW[k][m]
print("list used by year, and gap to the delivered file", said)
for name, w, a in (("bare", W, "2023-11"), ("with the list", WY, "2024")):
    s = lambda x: pd.Series(x, days + pd.Timedelta(days=1))[a:"2026-12-21"]
    old = show(f"{name}: resized for free (delivered)", s(account(w, r, fu, can, drift=False)[0]))
    o, t = account(w, r, fu, can)
    new = show(f"{name}: ONE ACCOUNT, every resize paid", s(o))
    b, t2 = account(w, r, fu, can, band=.001)
    show(f"{name}: one account, differences under 0.1% left alone", s(b))
    print("   turnover a day: wished", round(float(s(account(w, r, fu, can, drift=False)[1]).mean()), 3), "real", round(float(s(t).mean()), 3), "with band", round(float(s(t2).mean()), 3))
    save("big_money_lean" + ("_with_list" if name != "bare" else ""), new)
