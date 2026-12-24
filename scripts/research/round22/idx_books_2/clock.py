"""Up-day clock on the Vote Book (five neural start days): a target that rises by over 1% waits until the stock closes up, at most k sessions. With bands, a yearly choice, the plain average of all versions, and random waits of the same odds. clock.py <table> [cost]"""
from eng import *
w = sys.argv[1]; cx = float(sys.argv[2]) if len(sys.argv) > 2 else 1.; s = D(w); W = np.load(s.path / "W5.npy").astype("float64"); F = np.asarray(s.a["F"], "float64"); up = np.zeros(F.shape, bool); up[1:] = F[1:] > F[:-1]; a = s.at("2009-12-01"); ex = pd.Series(s.rate, s.days); sh = lambda r, y0="2011": (r[y0:] - ex[y0:]).mean() / r[y0:].std() * 243 ** .5
def wait(W, go, k):
    H = W.copy(); c = np.zeros(s.N, int); h = W[a].copy()
    for t in range(a + 1, s.T):
        x = W[t]; rise = x > h + .01; ok = ~rise | go[t] | (c >= k); c = np.where(ok, 0, c + 1); h = np.where(ok, x, np.minimum(h, x)); H[t] = h
    return H
bands = (.01, .02, .03, .04, .05); WT = {0: W} | {k: wait(W, up, k) for k in (3, 5, 10)}; R = {}
for k, X in WT.items():
    for b in bands: R[k, b] = s.account(X, cx=cx, band=b)["ret"]
b0 = R[0, .01]; day0 = None
print(f"{w} cost {cx}: gain in Sharpe over bills by wait (rows) and band (columns), base {st(b0)['cagr']:.1f}% {sh(b0):.2f}")
for k in WT: print(f"  wait {k:2d}: " + " ".join(f"{sh(R[k, b]) - sh(b0):+.2f}" for b in bands) + "   a year " + " ".join(f"{st(R[k, b])['cagr']:.1f}" for b in bands))
def chain(keys, y0=2013): return pd.concat([R[max(keys, key=lambda q: sh(R[q][:str(Y - 1)]))][str(Y)] for Y in range(y0, 2027)])
for nm, keys in (("waits only", [(k, .01) for k in WT]), ("bands only", [(0, b) for b in bands]), ("both", list(R))):
    c = chain(keys); line(f"chosen each January: {nm}", c, b0, "2013", False); m = sum(R[q] for q in keys) / len(keys); line(f"  plain average: {nm}", m, b0, "2011", False)
m = sum(R.values()) / len(R); line("average of all 20", m, b0); print("  four periods: " + " ".join(f"{a_}-{z}: {sh(m[a_:z], a_) - sh(b0[a_:z], a_):+.2f}" for a_, z in (("2011", "2014"), ("2015", "2018"), ("2019", "2022"), ("2023", "2026"))))
rng = np.random.default_rng(2); p = up.mean(1, keepdims=True); z = {k: [] for k in (5, 10)}; pr = np.array([up[t][W[t] > 0].mean() if (W[t] > 0).any() else .5 for t in range(s.T)])[:, None]
for _ in range(12):
    g = rng.random(F.shape) < pr
    for k in z: z[k].append(sh(s.account(wait(W, g, k), cx=cx)["ret"]) - sh(b0))
for k in z: print(f"  random waits, at most {k}: {np.mean(z[k]):+.2f} sd {np.std(z[k]):.2f} best {max(z[k]):+.2f}; the up day {sh(R[k, .01]) - sh(b0):+.2f}")
d_ = (m - b0)["2011":].to_numpy(); x, y = m["2011":].to_numpy(), b0["2011":].to_numpy(); n = len(x); g = []
for _ in range(1500): i = (rng.integers(0, n, n // 60 + 1)[:, None] + np.arange(60)).ravel()[:n] % n; g.append(x[i].mean() / x[i].std() * 243 ** .5 - y[i].mean() / y[i].std() * 243 ** .5)
print(f"  block draws of the Sharpe gain of the average: middle {np.median(g):+.2f}, 5% to 95% {np.percentile(g, 5):+.2f} to {np.percentile(g, 95):+.2f}, above zero {np.mean(np.array(g) > 0):.0%}"); trials("clock " + w, 20, "waits x bands on the Vote Book")
