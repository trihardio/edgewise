"""Same January picks, a random fifth of candidates missed (12 draws): median result per condition, so one lucky path does not decide."""
import sys; from book import *; from stress import fixed
s = sys.argv[1]; D = load(s); F = features(D); 
R = grid(D, F); R.columns = ["|".join(map(str, c)) for c in R.columns]; R.to_parquet(ME / f"data/grid_{s}.parquet"); x, P = chain(R); stats(x, s + " base"); x.rename("ret").rename_axis("date").to_csv(ME / f"returns_trend_{s}.csv")
c2 = pd.DataFrame({k: v for k, v in grid(D, F, cm=2.).items()}); c2.columns = R.columns; stats(chain(c2)[0], "costs x2, own picks"); stats(fixed(D, F, P, cm=2.), "costs x2, same picks")
base = {k: F[k] for k in ("mom", "calm", "sum")}
cg = lambda z: ((1 + z).prod() ** (252 / len(z)) - 1) * 100
def row(nm, rnd=False, **kw):
    a = []
    for k in range(12):
        g = np.random.default_rng(100 + k); u = g.random(F["cand"].shape, np.float32); hit = u > .2
        for q in base: F[q] = np.where(hit & F["cand"], u if rnd else base[q], np.nan).astype(np.float32)
        a.append(fixed(D, F, P, **kw))
    for q in base: F[q] = base[q]
    A = np.array([[cg(z), sharpe(z), 100 * (1 - (1 + z).cumprod() / (1 + z).cumprod().cummax()).max(), cg(z["2023":])] for z in a]); lo, md, hi = np.percentile(A, [5, 50, 95], axis=0)
    print(f"{nm:34s} CAGR {md[0]:5.1f} ({lo[0]:.1f}..{hi[0]:.1f}) Sh {md[1]:.2f} ({lo[1]:.2f}..{hi[1]:.2f}) DD {md[2]:.0f} | 2023-26 {md[3]:.1f} ({lo[3]:.1f}..{hi[3]:.1f})", flush=True)
row("1x costs"); row("2x costs", cm=2.); row("no costs", cm=0.); row("random order in state", rnd=True)
for A0 in (1e8, 5e8, 2e9): row(f"account Rp {A0/1e6:.0f}m, impact 10% x sqrt", acct=A0, pc=.1, impact=.1)
