"""Entry days of the 11 weak rules for the names whose prices changed; the rest is taken from the round 19 review. First recomputes 12 old names, to see that the app's engine still gives the same days."""
import sys, pathlib; D = pathlib.Path("scripts/research/round22/idx_dead/data").resolve(); sys.dont_write_bytecode = True
M = D / "mirror/new/scripts/research/round19/review_rescue_stocks"; A = D / "mirror/old/scripts/research/round19/review_rescue_stocks"; sys.path.insert(0, str(M))
import numpy as np, signals as s
if __name__ == "__main__":
    a, b = np.load(A / "data/splice.npz"), np.load(M / "data/splice.npz"); raw = np.load("scripts/research/round19/review_rescue_stocks/data/splice.npz"); S = np.load("scripts/research/round19/review_rescue_stocks/data/sig.npz")["S"]
    print("names same", (a["names"] == b["names"]).all(), "days", len(a["days"]), len(b["days"]), len(raw["days"]), "sig", S.shape); assert (a["days"] == b["days"]).all()
    q = b["days"].searchsorted(raw["days"]); keep = np.isin(raw["days"], b["days"]); full = np.zeros((len(S), len(b["days"]), len(b["names"])), bool); at = {n: i for i, n in enumerate(b["names"])}; cj = np.array([at[n] for n in raw["names"]])
    for i in range(len(S)): full[i][np.ix_(q[keep], cj)] = S[i][keep]
    ch = np.flatnonzero((np.nan_to_num(a["C"]) != np.nan_to_num(b["C"])).any(0)); print("columns changed", len(ch), flush=True)
    np.savez_compressed(A / "data/sig.npz", S=full); s.ME = M; s.init(); rng = np.random.default_rng(1).choice(np.setdiff1d(np.arange(len(b["names"])), ch), 12, False); cut = np.datetime64("2030-01-01"); d = n = 0
    for j in rng: m = s.work((int(j), cut))[1]; d += (m != full[:, :, j]).sum(); n += m.sum()
    print("12 old names: signals", n, "different", d, flush=True); err = 0
    for j in ch: _, m, e = s.work((int(j), cut)); full[:, :, j] = m; err += e
    np.savez_compressed(M / "data/sig.npz", S=full); print("errors", err, "signals added", full[:, :, ch].sum())
