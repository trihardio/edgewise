"""Recovery wishes (all versions, recovery.py) laid over the live Vote Book, one session sooner, in ONE account: idle money of the Vote Book buys the recovery names. Compared with the Vote Book alone at equal swings, with the Vote Book
simply made bigger, and with the same recovery wishes dealt to other days (weeks shuffled) or other stocks. Orders of 2020-24 at the day's average price."""
from recovery import *
s = setup(); fills(s, "mean"); V = np.load(s.path / "W5i.npy").astype("float64"); S = np.load(ME / "data/rec_mean.npy").astype("float64"); y0 = "2011"; a0 = s.at("2010-06-01")
def add(V, S, k): room = np.maximum(1 - V.sum(1), 0); x = k * S; return V + x * np.minimum(room / np.maximum(x.sum(1), 1e-9), 1)[:, None]
acc = lambda W, cx=1., b=.01, c=.10: s.account(W, cx=cx, band=b, cmax=c)
b1, b2 = acc(V), acc(V, 2.); base = b1["ret"]; line("Vote Book sooner", base, None, y0); line("  2x costs", b2["ret"], None, y0); rec = acc(S, 1., .005)["ret"]; line("Recovery, all in one", rec, base, y0); print("   daily correlation", round(rec[y0:].corr(base[y0:]), 2), "weekly", round(rec[y0:].rolling(5).sum()[::5].corr(base[y0:].rolling(5).sum()[::5]), 2))
R = {"vote": base, "vote_x2": b2["ret"], "rec": rec, "rec_x2": acc(S, 2., .005)["ret"]}
for k in (1., 2., 3.):
    W = add(V, S, k); z = acc(W); R[f"over{k:.0f}"] = z["ret"]; line(f"Vote + {k:.0f}x recovery", z["ret"], base, y0); d = z["ret"][y0:] * base[y0:].std() / z["ret"][y0:].std() - base[y0:]; print(f"   t at equal swings {d.mean() / d.std() * len(d) ** .5:.1f}, invested {z['inv'][s.at(y0):].mean():.2f} against {b1['inv'][s.at(y0):].mean():.2f}")
    z2 = acc(W, 2.); R[f"over{k:.0f}_x2"] = z2["ret"]; line("   2x costs", z2["ret"], b2["ret"], y0)
for k in (1.15, 1.3):
    W = V * np.minimum(k, 1 / np.maximum(V.sum(1), 1e-9))[:, None]; line(f"Vote alone, {k}x bigger where cash is left", acc(W, 1., .01, .10 * k)["ret"], base, y0)
line("half and half, two accounts", (base + rec) / 2, base, y0); line("  recovery 3x bigger, one account", acc(np.minimum(3 * S, .1) / np.maximum(np.minimum(3 * S, .1).sum(1), 1)[:, None], 1., .01)["ret"], base, y0)
rng = np.random.default_rng(4); z = []; w = []
for i in range(12):
    X = S.copy()
    for t in range(a0, s.T):                              # same sizes, other liquid stocks: one deal per stock for the whole history of a year
        if t == a0 or s.yr[t] != s.yr[t - 1]: c = np.flatnonzero(s.pool[max(0, t - 5):t + 240].mean(0) > .5); p = np.arange(s.N); p[c] = rng.permutation(c)
        X[t] = 0; X[t, p] = S[t]
    z.append(st(acc(add(V, X, 2.))["ret"], base, y0)["dsh"]); sh = int(rng.integers(300, 3500)); X = np.zeros_like(S); X[a0:] = np.roll(S[a0:], sh, 0); w.append(st(acc(add(V, X, 2.))["ret"], base, y0)["dsh"])
print("Sharpe added by 2x recovery dealt to other stocks (12):", np.round(np.mean(z), 2), "best", np.round(max(z), 2), "| moved to other dates (12):", np.round(np.mean(w), 2), "best", np.round(max(w), 2)); pd.DataFrame(R).to_parquet(ME / "data/overlay.parquet")
