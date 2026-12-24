"""On the one-session-sooner Vote Book: leave out wanted names that lost strength (20-session return), with a yearly choice and random drops; and more weight on names with a fresh change of directors. drop.py <table>"""
from eng import *
w = sys.argv[1]; s = D(w); W = np.load(s.path / "W5i.npy").astype("float64"); F = np.asarray(s.a["F"], "float64"); T, N = s.T, s.N; ex = pd.Series(s.rate, s.days); sh = lambda r, y0="2011": (r[y0:] - ex[y0:]).mean() / r[y0:].std() * 243 ** .5
lag = lambda n: np.vstack([np.full((n, N), np.nan), F[:-n]]); K = dict(band=.02); held = W > 0
def refill(X): a, b = W.sum(1), X.sum(1); return X * np.minimum(np.where(b > 0, a / np.maximum(b, 1e-9), 1), 1.25)[:, None]      # the money goes to the other names, at most a quarter more each
def noadd(M):
    X = W.copy()
    for t in range(s.at("2009-12-01"), T): X[t] = np.where(M[t], np.minimum(W[t], X[t - 1]), W[t])
    return X
base = s.account(W, **K)["ret"]; line(f"{w} base, band 2%", base); R = {"none": base}
with np.errstate(invalid="ignore"):
    M = {(n, c): F / lag(n) - 1 < c for n in (10, 20, 40) for c in (-.05, 0, .05, .1)}
for k, m in M.items():
    for how in ("sell", "no add"): X = refill(np.where(m, 0, W)) if how == "sell" else refill(noadd(m)); R[k + (how,)] = s.account(X, **K)["ret"]
for k in M: print(f"  {k[0]:2d}-session return under {k[1]:+.0%}: sell {sh(R[k + ('sell',)]) - sh(base):+.2f} ({st(R[k + ('sell',)])['cagr']:.1f}%)  no add {sh(R[k + ('no add',)]) - sh(base):+.2f} ({st(R[k + ('no add',)])['cagr']:.1f}%)  flagged {(m := M[k])[held].mean():.0%}")
c = pd.concat([R[max(R, key=lambda q: sh(R[q][:str(Y - 1)]))][str(Y)] for Y in range(2013, 2027)]); line("chosen each January", c, base, "2013"); print("   picks", [max(R, key=lambda q: sh(R[q][:str(Y - 1)])) for Y in range(2013, 2027)])
for how in ("sell", "no add"): line(f"average of all, {how}", sum(v for k, v in R.items() if k != "none" and k[2] == how) / 12, base)
rng = np.random.default_rng(3); z = []
for _ in range(12):                                                                    # same share of names, flagged by another name's strength
    p = rng.permutation(N); m = M[20, 0][:, p]; z.append(sh(s.account(refill(noadd(m)), **K)["ret"]) - sh(base))
print(f"  another stock's strength, no add: {np.mean(z):+.2f} sd {np.std(z):.2f} best {max(z):+.2f}")
nt = pd.read_parquet(ME / "data/notices.parquet"); y0 = "2023-08"; b1 = base[y0:]
def win(kind, n, jj=None):
    m = np.zeros((T, N), bool); q = nt[nt.kind == kind]
    for d_, j in zip(q.d, q.j if jj is None else jj[q.j.to_numpy()]): m[d_:d_ + n, j] = True
    return m
for kind in ("mgmt", "board"):
    for n in (20, 60):
        f = lambda m, x: s.account(refill(np.where(m, x * W, W)), **K)["ret"][y0:]; r = f(win(kind, n), 1.5); r2 = f(win(kind, n), 2.); z = [sh(f(win(kind, n, rng.permutation(N)), 1.5), y0) - sh(b1, y0) for _ in range(10)]; print(f"  {kind} notice within {n}: weight x1.5 {sh(r, y0) - sh(b1, y0):+.2f}, x2 {sh(r2, y0) - sh(b1, y0):+.2f}; other companies' notices {np.mean(z):+.2f} sd {np.std(z):.2f} best {max(z):+.2f}", flush=True)
trials("drop " + w, len(R) + 8, "dropping wanted names without strength; more weight after a change of directors")
