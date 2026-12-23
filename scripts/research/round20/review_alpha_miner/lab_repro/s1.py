"""Stage 1: score n random formulas on the real panel and on R shuffled copies. Usage: s1.py seed n R [top]"""
from am import *
import pickle
seed, n, R = map(int, sys.argv[1:4]); top = int(sys.argv[4]) if len(sys.argv) > 4 else 150
kind = sys.argv[5] if len(sys.argv) > 5 else ""
idx = kind.startswith("idx"); P = Panel("idx", end="2026-12-22", R=R, seed=99) if idx else Panel(R=R, top=top, seed=99); FLOW = ("tk", "tkus", "tkasia", "tkup", "tkdn", "nbuy", "fc", "fu", "pr", "bs", "st")
KN = [(O["NEUK"], len(P.names) - 3, 3)]; gi = dict(modes=((4, 1),), kk=(20,), H=(10, 20, 40, 60), long=True, D=(5, 10, 20, 60, 120, 250)); gk = gi if kind == "idx" else gi | dict(end=KN) if kind == "idxneu" else dict(skip=FLOW, end=KN, modes=((0, .7), (3, .3))) if kind == "new" else dict(end=KN, modes=((0, .7), (3, .3))) if kind == "neu" else {}
if kind == "idxabs": gk = gi | dict(modes=((5, 1),), kk=(10, 20), H=(3, 10, 20, 40), gate=.8)
if idx: gk |= dict(neu=("vo", "be", "sz"))
F = Grammar(P, seed, **gk).many(n); t = time.time(); Gd, Cd, Nw = [], [], []
for i in range(0, n, 1000):
    G, C, N = P.many(F[i:i + 1000]); Gd.append((G * 100).astype(np.float16)); Cd.append((C * 100).astype(np.float16)); Nw.append((N * 100).astype(np.float16)); print(i, round(time.time() - t), flush=True)
np.savez(ME / f"data/s1_{seed}{kind}_{top}.npz", G=np.concatenate(Gd), C=np.concatenate(Cd), N=np.concatenate(Nw)); pickle.dump(F, open(ME / f"data/s1_{seed}{kind}_{top}.pkl", "wb"))
