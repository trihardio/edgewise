"""Strength before adding: a wanted name is bought or raised only while its n-session return is over c. Sales never wait. Fine grid, bands, a yearly choice, and the same gate read from another stock. gate.py <table> [cost]"""
from eng import *
w = sys.argv[1]; cx = float(sys.argv[2]) if len(sys.argv) > 2 else 1.; s = D(w); tag = "" if cx == 1 or w == "mix" else f"_cx{cx:.0f}"; tag = tag if (s.path / f"W5i{tag}.npy").exists() else ""; W = np.load(s.path / f"W5i{tag}.npy").astype("float64"); H = np.load(s.path / f"W5h{tag}.npy").astype("float64"); F = np.asarray(s.a["F"], "float64"); T, N = s.T, s.N; ex = pd.Series(s.rate, s.days); sh = lambda r, y0="2011": (r[y0:] - ex[y0:]).mean() / r[y0:].std() * 243 ** .5; a = s.at("2009-12-01")
lag = lambda n: np.vstack([np.full((n, N), np.nan), F[:-n]]); sumW = W.sum(1)
def gate(ok, top=1.25):
    X = W.copy()
    for t in range(a, T): X[t] = np.where(ok[t], W[t], np.minimum(W[t], X[t - 1]))
    b = X.sum(1); return X * np.minimum(np.where(b > 0, sumW / np.maximum(b, 1e-9), 1), top)[:, None]
live = s.account(H, cx=cx)["ret"]; base = s.account(W, cx=cx, band=.02)["ret"]; print(f"== {w} cost {cx}"); line("live rule, five neural days", live); line("one session sooner, band 2%", base, live); R = {("none", 0, 1.25): base}; ns, cs = (5, 7, 10, 15, 20), (0, .05, .075, .1, .125, .15, .2)
for top in (1.25, 1.):
    print(f"gain in Sharpe over the band-2% book, rows sessions, columns threshold {cs}, refill up to {top}")
    for n in ns:
        r_ = F / lag(n) - 1
        for c in cs:
            with np.errstate(invalid="ignore"): R[n, c, top] = s.account(gate(r_ > c, top), cx=cx, band=.02)["ret"]
        print(f"  {n:2d}: " + " ".join(f"{sh(R[n, c, top]) - sh(base):+.2f}" for c in cs) + "   a year " + " ".join(f"{st(R[n, c, top])['cagr']:.0f}" for c in cs), flush=True)
def pick(Y, keys): return max(keys, key=lambda q: sh(R[q][:str(Y - 1)]))
ks = list(R); c = pd.concat([R[pick(Y, ks)][str(Y)] for Y in range(2013, 2027)]); line("CHOSEN each January", c, base, "2013"); print("   ", [pick(Y, ks)[:2] for Y in range(2013, 2027)]); line("  band-2% book, same years", base, None, "2013"); line("  live rule, same years", live, None, "2013"); c.to_frame("ret").to_csv(ME / f"data/gate_{w}_cx{cx:.0f}.csv")
m = sum(v for k, v in R.items() if k[0] != "none" and k[2] == 1.25) / (len(ns) * len(cs)); line("average of the whole grid", m, base); print("  four periods: " + " ".join(f"{x}-{y}: {sh(m[x:y], x) - sh(base[x:y], x):+.2f}" for x, y in (("2011", "2014"), ("2015", "2018"), ("2019", "2022"), ("2023", "2026"))))
rng = np.random.default_rng(6); z = []
with np.errstate(invalid="ignore"): ok = F / lag(10) - 1 > .1
for _ in range(12): z.append(sh(s.account(gate(ok[:, rng.permutation(N)]), cx=cx, band=.02)["ret"]) - sh(base))
share = ok[W > 0].mean()
for _ in range(6): g = pd.DataFrame(rng.random((T, N)) < 1 - (1 - share) ** (1 / 3)).rolling(3, min_periods=1).max().to_numpy() > 0; z.append(sh(s.account(gate(g), cx=cx, band=.02)["ret"]) - sh(base))
print(f"  gate read from another stock (12) and random spells of the same share {share:.0%} (6): {np.mean(z[:12]):+.2f} best {max(z[:12]):+.2f}; {np.mean(z[12:]):+.2f} best {max(z[12:]):+.2f}; real {sh(R[10, .1, 1.25]) - sh(base):+.2f}"); trials(f"gate {w} {cx:.0f}", len(R), "strength before adding on the sooner Vote Book")
