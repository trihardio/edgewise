"""Nine live IDX books (the reviewers' own simulators, through round21/vetoes/idx_books.py) with a flag list of this lab.
books.py <book> <flags parquet> <kind> <twins>. Versions: window 20/40/60/120 sessions, no new purchase or sale too, known 5 sessions late, double costs, on top of the
live do-not-hold list. Twins: the same flags dealt to other stocks that traded, matched on turnover the same day. Daily returns -> data/bk_<kind>_<book>.parquet."""
import sys, pathlib, json, time; sys.dont_write_bytecode = True
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; RR = ME.parents[1]; V = RR / "round21/vetoes"; sys.path.insert(0, str(V))
import idx_books as B
from idx_flags import mask
b, fp, kind, K = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
F = pd.read_parquet(ME / "data" / fp); F = F[F.kind == kind].reset_index(drop=True); days, names, f = B.BOOKS[b](); days = pd.DatetimeIndex(days); yr = days.year.values
old = B.F; P = {int(y): v for y, v in json.load(open(V / "data/roll_picks.json")).items()}; live = np.zeros((len(days), len(names)), bool)
for y, v in P.items():
    for x in v:
        k, n = (x.split(" ") + [None])[:2]; m = mask(days, names, [k], old, n=int(n) if n else None); live[yr == y] |= m[yr == y]
# twins: for each flag a random stock among the 15 on either side in 20-day turnover on that day
A = RR / "round22/idx_books_2/data/new"; vd = pd.DatetimeIndex(np.load(A / "days.npy")); vn = np.array([str(x)[:4] for x in np.load(A / "names.npy")]); v20 = np.load(A / "v20.npy", mmap_mode="r"); tr = np.load(A / "tr.npy", mmap_mode="r"); rng = np.random.default_rng(23)
rank = {}
for d in F.d0.unique():
    i = min(vd.searchsorted(d), len(vd) - 1); v = np.where(tr[max(0, i - 10):i + 1].any(0), np.nan_to_num(np.asarray(v20[i], float)), -1); rank[d] = [vn[j] for j in np.argsort(v) if v[j] >= 0]
def twin():
    G = F.copy(); c = []
    for d, g in F.groupby("d0"):
        L = rank[d]; bad = set(g.code)
        for i, x in g.code.items():
            p = L.index(x) if x in L else rng.integers(len(L)); o = [y for y in L[max(0, p - 20):p + 21] if y not in bad]; c.append((i, o[rng.integers(len(o))]))
    G.loc[[i for i, _ in c], "code"] = [x for _, x in c]; return G
def st(r, a="2021"): r = r[a:]; e = (1 + r).cumprod(); y = len(r) / 242; return 100 * (e.iloc[-1] ** (1 / y) - 1), r.mean() / r.std() * 242 ** .5, -100 * (e / np.maximum(e.cummax(), 1) - 1).min()
R = {}; t0 = time.time(); R["base"] = f(); one = time.time() - t0; z0 = st(R["base"]); print(f"== {b} base {z0[0]:.1f}% Sh {z0[1]:.2f} DD {z0[2]:.0f} ({one:.1f}s a run) flags {len(F)}", flush=True)
def show(n, r, base): z, z1 = st(r), st(base); d = (r - base)["2021":]; print(f"{n:22s} d {z[0] - z1[0]:+5.1f}pt dSh {z[1] - z1[1]:+.2f} DD {z[2]:.0f} t {d.mean() / d.std() * len(d) ** .5 if d.std() else 0:+.1f} |", " ".join(f"{100 * v:+.1f}" for v in d.groupby(d.index.year).sum()), flush=True)
for n in (20, 40, 60, 120):
    m = mask(days, names, [kind], F, n=n)
    for h, ex in (("no buy", False), ("sell", True)): R[f"{n} {h}"] = f(m, ex); show(f"{n} {h}", R[f"{n} {h}"], R["base"])
m = mask(days, names, [kind], F, n=60); R["late5"] = f(mask(days, names, [kind], F, n=55, lag=5), True); show("60 sell, 5 late", R["late5"], R["base"])
R["base2"] = f(cost=2.); R["60 sell2"] = f(m, True, cost=2.); show("60 sell, 2x costs", R["60 sell2"], R["base2"])
R["live"] = f(live, True); show("live list alone", R["live"], R["base"]); R["live+"] = f(live | m, True); show("live list + flag", R["live+"], R["live"])
T = [f(mask(days, names, [kind], twin(), n=60), True) for _ in range(K)]
if K:
    a = np.array([st(r) for r in T]); z = st(R["60 sell"]); print(f"TWINS {K}: median d {np.median(a[:, 0]) - z0[0]:+.1f}pt, 95% {np.percentile(a[:, 0], 95) - z0[0]:+.1f}; real beats {100 * (a[:, 0] < z[0]).mean():.0f}% on return, {100 * (a[:, 1] < z[1]).mean():.0f}% on Sharpe")
    for k, r in enumerate(T): R[f"twin{k}"] = r
pd.DataFrame(R).astype("float32").to_parquet(ME / f"data/bk_{kind}_{b}.parquet")
