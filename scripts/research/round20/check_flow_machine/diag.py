"""How the leak could reach the book, and what it does to the next January pick. Uses run.py's functions without running it."""
import sys
sys.argv = ["run.py", "none"]
src = open("run.py").read().replace("main(sys.argv[1])\n", "")
exec(src)
P = Panel()
u, now = P.uni(100) & P.taker.rolling(7, min_periods=5).mean().notna(), member(P)
h, out = P.fact("ls_mean").notna(), u & ~now
nxt, inv = P.net.shift(-1), 1 / P.vol.clip(lower=.01)
S = slice("2021-12-31", "2026-10-30")
iw = lambda m: inv.where(m).div(inv.where(m).sum(axis=1), axis=0)  # noqa: E731
A, B = out & h, out & ~h
d = ((iw(A) * nxt).sum(axis=1) - (iw(B) * nxt).sum(axis=1)).where((A.sum(axis=1) > 2) & (B.sum(axis=1) > 2))[S].dropna() / 2
print("top 100, non-members only: long has-file, short no-file, before costs: Sharpe %.2f, %.0f%% a year (sum), days %d" % (g(d), d.mean() * 36500, len(d)))
for m in ("base", "mask", "drop"):
    T = pd.read_parquet(f"data/T_{m}.parquet").astype(float)
    r = T * nxt
    f = lambda k: "net weight %+.4f gross %.3f earns %+.1f%% a year" % (T.where(k).sum(axis=1)[S].mean(), T.where(k).abs().sum(axis=1)[S].mean(), r.where(k).sum(axis=1)[S].mean() * 36500)  # noqa: E731
    print(f"{m:5} enters-next-month coins (has file): {f(A)} | non-members without a file: {f(B)} | members: {f(u & now)}")
# the t of each fact at the end of October 2026, the last day with files: the lab's past books against the repaired ones
M = ML(P); M.X = M.X.copy(); old = pd.read_parquet(LAB / "zoo_gross.parquet"); ii, jj = M.d, M.L.s.to_numpy().astype(int)
for k, x in ten(P).items():
    v = pct(x.replace([np.inf, -np.inf], np.nan), u & now).to_numpy()[ii, jj].astype(np.float32); M.L[k] = v; M.X[:, M.feats.index(k)] = np.nan_to_num(v)
new = zoo(P, M, TEN)
def t_(Z, end):
    p = Z[TEN][str(START.date()):end]; p = p.where(p != 0); return (p.mean() / p.std() * np.sqrt(p.notna().sum())).round(2)
print(pd.DataFrame({f"{e[:7]} {n}": t_(Z, e) for e in ("2023-12-31", "2024-12-31", "2025-12-31", "2026-10-31") for n, Z in (("lab", old), ("fix", new))}).to_string())
