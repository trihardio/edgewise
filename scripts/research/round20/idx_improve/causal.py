"""Scramble every price, rank and score after a date and rebuild: targets and returns up to that date must not move. `causal.py save` first, then with CUT set."""
import sys, os; from simple import *
f = ME / "data/causal_ref.npz"
A, B = votesS("L", 40), votesS("N", 30); W = joined(A, B, x=1.25); r = run([], W=W, smax=.15, **KW)
if not CUT: np.savez(f, W=W, r=r.to_numpy()); print("saved", W.shape)
else:
    c = int(CUT); z = np.load(f); a = at("2010-01-01"); d = np.abs(z["W"][:c + 1] - W[:c + 1]); e = np.abs(z["r"][:c + 1 - a] - r.to_numpy()[:c + 1 - a]); g1_ = run([Lv(LG[437])]).to_numpy()[:c + 1 - a]; G = grid("L")[name(LG[437])]; print("cut after", IDX[c].date(), "targets that moved", int((d > 1e-6).sum()), "of", int((z["W"][:c + 1] > 0).sum()), "| returns that moved", int((e > 1e-9).sum()), "of", len(e), "| after the cut they do move:", bool(np.abs(z["W"][c + 5:] - W[c + 5:]).max() > 1e-3))
