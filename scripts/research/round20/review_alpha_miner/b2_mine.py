"""Own miner, one bag: b2_mine.py seed n kind pos pool"""
import sys, time; from rv import *
seed, n, kind, pos, pool = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4], int(sys.argv[5])
P = panel(pool, pos, kind); t0 = time.time(); f, G, K = mine(P, seed, n); print("mined", n, round(time.time() - t0), "s", flush=True)
B = pick(P, f, G, K); np.save(f"data/own_{seed}_{kind}_{pos}_{pool}.npy", B)
S = scale(smooth(B), 1); nm = f"{seed} {kind} {pos} {pool}"
show(nm, series(S, P)); show(nm + " 2x cost", series(S, P, 2)); print("gross", round(float(np.abs(S).sum(1)[800:].mean()), 2), round(time.time() - t0), "s")
