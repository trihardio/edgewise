"""Same dose test on round 19's real Neural Rank score (paper book): 0.75 nets + 0.25 smooth, plus a dose of the link score, and of peer-relative strength alone."""
from ln import *
import glob, itertools
p = load("2000-01-01"); M = R19 / "ml_idx/data"; L = pd.read_parquet(M / "long.parquet", columns=["i", "j", "smooth"]); T, N = p["Cf"].shape; off = len(np.load(M / "px.npz")["idx"]) - T; i, j = L.i.to_numpy() - off, L.j.to_numpy(); a = int(p["idx"].searchsorted(pd.Timestamp("2011-01-03"))); mid = int(p["idx"].searchsorted(pd.Timestamp("2019-01-02"))); g = p["br"] > .4
def W(s): w = np.full((T, N), np.nan, "float32"); w[i, j] = s; return w
net = .75 * np.mean([pct(W(np.load(M / f"pred_{t}_{k}.npy"))) for t in ("n", "s2") for k in ("x20", "x60", "x120", "tr", "trm", "x60m")], 0) + .25 * pct(W(L.smooth.to_numpy()))
lr = np.nanmean([pct(W(np.load(q))) for q in sorted(glob.glob(str(D / "pr_links_ridge_*.npy")))], 0); X = pd.read_parquet(D / "links_long.parquet", columns=["g_peer20", "g_peer60"]); gp = 1 - pct(W((X.g_peer60 + X.g_peer20).to_numpy())); shapes = [dict(N=n, keep=k, every=e) for n, k, e in itertools.product((5, 10, 15), (2.5, 4), (5, 21))]; O = {}
def run(nm, S):
    R = pd.concat([sim(p, S, a, T - 1, gate=g, **s) for s in shapes] + [sim(p, S, a, T - 1, gate=g, N=10, keep=4, every=5, off=o) for o in range(1, 5)], axis=1); m = np.array([met(R.iloc[:, c])[:3] for c in range(12)]); h1, h2 = (np.mean([met(R.iloc[s, c])[0] for c in range(12)]) for s in (slice(0, mid - a), slice(mid - a, None))); bk = R.iloc[:, [8 - 0] + list(range(12, 16))].mean(axis=1) if 0 else R.iloc[:, [6] + list(range(12, 16))].mean(axis=1); O[nm] = bk; q = met(bk)
    print(f"{nm:<18} 12 shapes {m[:, 0].mean():.1f}%/y S{m[:, 1].mean():.2f} dd{m[:, 2].mean():.0f} | 11-18 {h1:.1f} 19-26 {h2:.1f} | paper shape {q[0]:.1f} S{q[1]:.2f} dd{q[2]:.0f}", " ".join(f"{y}:{v}" for y, v in years(bk).items()), flush=True)
run("neural", net)
for w in (.15, .3, .5): run(f"+{w} links", net + w * lr)
for w in (.15, .3): run(f"+{w} ahead of peers", net + w * gp)
rng = np.random.default_rng(1)
for s in range(3): z = lr[:, rng.permutation(N)]; run(f"+0.3 shuffled {s}", net + .3 * np.where(np.isfinite(net), np.where(np.isfinite(z), z, .5), np.nan))
pd.DataFrame(O).to_parquet(D / "h6_rets.parquet"); print("corr with neural", pd.DataFrame(O).corr()["neural"].round(2).to_dict()); log("h6_neural", 5, "link dose on the paper neural score")
