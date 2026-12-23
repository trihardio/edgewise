from ln import *
import glob
p = load("2000-01-01"); z = np.load(R19 / "ml_idx/data/px.npz"); L = pd.read_parquet(R19 / "ml_idx/data/long.parquet", columns=["i", "j"]); T, N = p["Cf"].shape; off = len(z["idx"]) - T; i, j = L.i.to_numpy() - off, L.j.to_numpy(); a = int(p["idx"].searchsorted(pd.Timestamp("2011-01-03"))); g = p["br"] > .4; ex = trails(p, 3., 100); R = {}
def W(s): w = np.full((T, N), np.nan, "float32"); w[i, j] = s; return w
P = {pathlib.Path(f).stem[3:]: pct(W(np.load(f))) for f in sorted(glob.glob(str(D / "pr_*.npy")))}
for k in ("links", "base", "both", "mix"):                                       # average of every model of that fact set
    q = [v for n, v in P.items() if n.startswith(k + "_")]
    if len(q) > 1: P[k + "_ALL"] = np.nanmean(q, 0)
if "base_ALL" in P and "links_ALL" in P: P["base+0.3links"] = P["base_ALL"] + .3 * P["links_ALL"]
for n, S in P.items():
    for lab, kw in (("keep4 gate", dict(keep=4, gate=g)), ("trail gate", dict(exit=ex, gate=g))):
        rs = [sim(p, S, a, T - 1, N=10, off=o, **kw) for o in ((0, 2) if "keep" in lab else (0,))]; r = pd.concat(rs, axis=1).mean(axis=1); R[f"{n}|{lab}"] = r; q = met(r); print(f"{n:<20}{lab:<11} {q[0]:.1f}%/y S{q[1]:.2f} dd{q[2]:.0f}", " ".join(f"{y}:{v}" for y, v in years(r).items()), flush=True)
pd.DataFrame(R).to_parquet(D / "h3_rets.parquet"); log("h3_sim", len(R), "rank books with and without link facts")
