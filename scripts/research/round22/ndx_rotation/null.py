"""Luck check for the rolling proof: give every company another company's strength history (same rhythm, same turnover, no information), build the vote books, choose each January the same way. 40 shuffles."""
import sys
from sim import *
from chain import chain
SETS = {"6m": ["r126", "r126_21", "rm126"], "12m": ["r252_21", "sr252", "rm252", "rel252"]}; g = np.load(D / "feat2.npz")
raw = {k: (g[k] if k in g.files else f[k]).astype("f4") for ks in SETS.values() for k in ks}
def books(perm, off=range(0, 21, 10)):
    X, nm = [], []
    for s, ks in SETS.items():
        for N in (3, 5, 10):
            for kf in (1, 2):
                for how in ("eq", "scap"): X.append(np.mean([run(rk(np.nan_to_num(raw[k][:, perm], nan=-9.)) if perm is not None else rk(k if k != "rel252" else raw[k]), N, 21, keep=N * kf, how=how, offs=off, start=2011).mean(1) for k in ks], 0)); nm.append(f"{s}|{N}|{kf}|{how}")
    return np.array(X), np.array(nm)
def line(X, nm): r, p = chain(X, nm, 2014, 5, "sharpe", 2011); s = stats(r, *span(2014, 2026)); return s["cagr"], s["sh"], s["alpha"], s["t"], s["over"]
if __name__ == "__main__":
    rows = [line(*books(None))]; print("real", np.round(rows[0], 2), flush=True); rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 0); n = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    for i in range(n): rows.append(line(*books(rng.permutation(K))))
    a = np.array(rows[1:]); print("shuffled", n, "mean", a.mean(0).round(2), "sd", a.std(0).round(2), "best", a.max(0).round(2)); np.save(D / f"null_{sys.argv[1] if len(sys.argv) > 1 else 0}.npy", a)
