"""Dollar account: is the dial worth anything against shifted dials, no dial, and plain mixes at equal swings?"""
import sys, pickle, lib; from lib import *
X, V, D, T, mixes = pickle.load(open(ME / "data/dollar.pkl", "rb")); A = ["SPX", "NDX", "ITB", "GLD"]
SETS = [("SPX", "GLD"), ("SPX", "NDX", "GLD"), ("SPX", "GLD", "ITB"), ("SPX", "NDX", "GLD", "ITB")]; lib.COMBOS[:] = [(0., .20), (1., .20)]
def acct(dial, sl=SLICES):
    T, _, _ = weights(X, V, SETS, dial); o = 0
    for k in sl: rows, W, q, qm = T[k]; r, _ = simulate(X, A, rows, W, q, qm, .0005); o = o + r.mean(2) / len(sl)
    return pd.DataFrame(o, X.index, ["dial", "nodial"])["1980":]
def eqvol(r, tgt): # mix with bills to the same daily swings over the whole span (hindsight size, same for all)
    x = r - X.cash.reindex(r.index); return X.cash.reindex(r.index) + x * tgt / x.std()
base = acct(D); my = pd.read_csv(ME / "data/dollar.csv", index_col=0, parse_dates=True).ret; sd = (my - X.cash.reindex(my.index)).std()
P = {"account": my, "fixed dial 20%": base.dial, "no dial": base.nodial, "S&P": X.SPX["1980":], "S&P+gold 60/40 daily": .6 * X.SPX["1980":] + .4 * X.GLD["1980":], "S&P/bond 60/40": .6 * X.SPX["1980":] + .4 * X.ITB["1980":], "SPX40 NDX20 GLD20 ITB20": .4 * X.SPX["1980":] + .2 * (X.NDX + X.GLD + X.ITB)["1980":], "equal four": .25 * (X.SPX + X.NDX + X.GLD + X.ITB)["1980":]}
for span in ("1980", "2004", "2015"):
    s2 = (my[span:] - X.cash.reindex(my[span:].index)).std(); print("--", span)
    for n, r in P.items(): print(f"{n:26s}", stats(r[span:], X.cash), "| at equal swings", stats(eqvol(r[span:], s2), X.cash))
rng = np.random.default_rng(7); ok = D.notna().all(axis=1).to_numpy(); i0 = int(np.argmax(ok)); m = len(D) - i0; res = []
b0 = stats(base.dial, X.cash); N = int(sys.argv[1]) if len(sys.argv) > 1 else 40
for j in range(N):
    s = int(rng.integers(260, m - 260)); d = D.copy(); d.iloc[i0:] = np.roll(D.to_numpy()[i0:], s, axis=0); z = stats(acct(d, [0, 6, 12]).dial, X.cash); res.append([z["cagr"], z["sharpe"], z["dd"]])
res = np.array(res); print("shifted dials", N, "cagr higher", (res[:, 0] > b0["cagr"]).mean(), "sharpe higher", (res[:, 1] > b0["sharpe"]).mean(), "smaller fall", (res[:, 2] < b0["dd"]).mean(), "median", np.median(res, 0).round(2), "real", b0)
