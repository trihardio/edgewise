"""Does a dose of link score improve round 19's kind of rank book, whatever the book's shape? Average over 12 shapes, for each dose, and for shuffled link scores."""
from ln import *
import glob, itertools
p = load("2000-01-01"); L = pd.read_parquet(R19 / "ml_idx/data/long.parquet", columns=["i", "j"]); T, N = p["Cf"].shape; i, j = L.i.to_numpy(), L.j.to_numpy(); a = int(p["idx"].searchsorted(pd.Timestamp("2011-01-03"))); mid = int(p["idx"].searchsorted(pd.Timestamp("2019-01-02"))); g = p["br"] > .4; yr = p["idx"].year.to_numpy()
i = i - (len(np.load(R19 / "ml_idx/data/px.npz")["idx"]) - T)
def W(s): w = np.full((T, N), np.nan, "float32"); w[i, j] = s; return w
f = lambda pat: np.nanmean([pct(W(np.load(q))) for q in sorted(glob.glob(str(D / pat)))], 0)
base, lr, la = f("pr_base_*.npy"), f("pr_links_ridge_*.npy"), f("pr_links_*.npy"); shapes = [dict(N=n, keep=k, every=e) for n, k, e in itertools.product((5, 10, 15), (2.5, 4), (5, 20))]; out = {}
def run(nm, S):
    R = pd.concat([sim(p, S, a, T - 1, gate=g, **s) for s in shapes], axis=1); m = np.array([met(R[c])[:3] for c in R]); h1 = np.array([met(R[c].iloc[:mid - a])[0] for c in R]); h2 = np.array([met(R[c].iloc[mid - a:])[0] for c in R]); av = R.mean(axis=1); out[nm] = av
    print(f"{nm:<20} cagr {m[:, 0].mean():.1f} sharpe {m[:, 1].mean():.2f} dd {m[:, 2].mean():.0f} | 2011-18 {h1.mean():.1f} 2019-26 {h2.mean():.1f} | mix", " ".join(f"{y}:{v}" for y, v in years(av).items()), flush=True)
run("base", base)
for w in (.15, .3, .5, 1.): run(f"+{w} ridge links", base + w * lr)
run("+0.3 all links", base + .3 * la); run("ridge links alone", lr)
rng = np.random.default_rng(5); q = []
for s in range(4): z = lr[:, rng.permutation(N)]; z = np.where(np.isfinite(base), np.where(np.isfinite(z), z, .5), np.nan); run(f"+0.3 shuffled {s}", base + .3 * z)
pd.DataFrame(out).to_parquet(D / "h4_rets.parquet"); log("h4_weight", 6, "dose of link score on 12 book shapes; 4 shuffles")
