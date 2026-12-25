"""Big Money Lean as in the main accounts, in round 22's reviewed simulator (review_coin_books_2/lib.py: each coin's own cost, memecoins 1% a side, do-not-hold list, dead coins):
best 20 of 486 versions each half year (what the live book trades) against all 243 follow versions."""
import sys, itertools
from common import *
sys.path.insert(0, str(RES / "round22/review_coin_books_2")); import lib as B
from lib import *
import common; st, H, show = common.st, common.H, common.show
s0 = days.get_loc(pd.Timestamp("2023-10-15")); fb, fg = facts("B"), facts("G"); sig = {q: rk(fb[q] + fg[q]) for q in fb}; K = [(f, w, c, b, h) for f, w in sig for c in (.1, .2, .3) for b in (0, .1, .2) for h in (1, 3, 7)]
WW = {v: B.book(sig[v[0], v[1]], v[2], v[3], v[4], s0).astype("float32") for v in K}; bad = np.load(RES / "round22/review_coin_books_2/data/w.npz")["bad"]; print("versions", 2 * len(K), "coins", k, days[s0].date(), days[-1].date(), flush=True)
def one(W): d = np.abs(np.diff(W, axis=0, prepend=0 * W[:1])); return (W * (R1 - F)).sum(1), (d * COST).sum(1)
V = {}
for v, W in WW.items(): g, c = one(W); V[1, v] = g - c; V[-1, v] = -g - c
KEY = list(V); V = pd.DataFrame({i: V[q] for i, q in enumerate(KEY)}, days).iloc[s0:]
pts = [t for t in pd.date_range("2024-07-01", days[-1], freq="MS") if t.month in (1, 7)]
def weights(n):
    W = np.zeros((len(days), k))
    for a, b in zip(pts, pts[1:] + [days[-1] + pd.Timedelta(days=9)]):
        p = V[V.index < a - pd.Timedelta(days=1)]; m = (days >= a) & (days < b); top = (p.mean() / p.std()).nlargest(n).index if n else range(0, len(KEY), 2)
        for c in top: W[m] += KEY[c][0] * WW[KEY[c][1]][m].astype(float) / len(top)
    return W
assert all(KEY[c][0] == 1 for c in range(0, len(KEY), 2))
s1 = days.get_loc(pd.Timestamp("2024-06-30")); cut = lambda x: x["2024-07-01":"2026-12-21"]; out = {}; X2 = {}; TO = {}
for n in (20, 1, 5, 10, 60, 120, 0):
    W0 = weights(n); W = ban(W0, bad); a, b = cut(account(W, 0., 1., s0=s1)), cut(account(W, 0., 2., s0=s1)); out[n], X2[n] = a, b; TO[n] = np.abs(np.diff(W[s1:], axis=0)).sum(1).mean(); od = (np.abs(np.diff(W[s1:], axis=0)) > .001).sum(1).mean()
    go("big_money_lean_r22_simulator", (f"best {n} each half year" + (" (live)" if n == 20 else "") if n else "all 243, nothing chosen") + f" [turn {TO[n]:.2f}, {od:.0f} orders]", n or 243, a, b, "with the do-not-hold list")
    if n != 20: print("   minus live, t:", *map(float, diff_t(a, out[20])), "| at 2x costs", *map(float, diff_t(b, X2[20])), "| at equal swings", *map(float, diff_t(a * float(out[20].std() / a.std()), out[20])), flush=True)
for nm, b_ in (("bare, no list", None),): a, b = (cut(account(weights(n), 0., 1., s0=s1)) for n in (20, 0)); show(nm + ": live 20", a); show(nm + ": all 243", b)
W2, W3 = ban(weights(20), bad), ban(weights(0), bad); late = lambda W: np.vstack([0 * W[:1], W[:-1]]); show("a day late: live 20", cut(account(late(W2), 0., 1., s0=s1))); show("a day late: all 243", cut(account(late(W3), 0., 1., s0=s1)))
for b_ in (.001, .0025, .005): x, y = cut(account(W2, b_, 1., s0=s1)), cut(account(W3, b_, 1., s0=s1)); print("band", b_, "live / all:", st(x)["cagr"], st(x)["sharpe"], "/", st(y)["cagr"], st(y)["sharpe"], "2x", st(cut(account(W2, b_, 2., s0=s1)))["cagr"], "/", st(cut(account(W3, b_, 2., s0=s1)))["cagr"], flush=True)
rng = np.random.default_rng(5); z = []
for _ in range(12):
    W = np.zeros((len(days), k))
    for c in rng.choice(243, 20, False): W += WW[K[c]].astype(float) / 20
    W[days < pts[0]] = 0; W = ban(W, bad); z.append((st(cut(account(W, 0., 1., s0=s1)))["cagr"], st(cut(account(W, 0., 2., s0=s1)))["cagr"]))
print("12 random sets of 20 follow versions: 1x low, middle, high", np.percentile([q[0] for q in z], [0, 50, 100]), "2x", np.percentile([q[1] for q in z], [0, 50, 100]))
save("big_money_lean_all_243", out[0]); save("lean_pick20", out[20]); (H / "returns_lean_pick20.csv").rename(H / "data/extra/returns_lean_pick20.csv"); X2[0].rename("ret").to_csv(H / "data/extra/lean_all243_2x.csv"); X2[20].rename("ret").to_csv(H / "data/extra/lean_pick20_2x.csv")
x = out[0]; print("green days", round((x > 0).mean(), 3), "weeks", round(((1 + x).resample("W").prod() > 1).mean(), 3), "months", round(((1 + x).resample("ME").prod() > 1).mean(), 3), "worst day", x.idxmin().date(), round(100 * x.min(), 2))
