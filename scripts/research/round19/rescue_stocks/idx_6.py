"""Better ranking of the pooled bad signals: walk-forward ridge on event facts (fit on trades closed before each January), rank mixes, ATR sizing, slot counts."""
from idx_book import *
B = Book(); q, F, f, Z = B.q, B.q["F"], B.fam, B.Z; ev = B.ev; g = lambda *n: np.any([F[f.index(x)] for x in n], 0); bad = g(*[x for x in f if x not in ("52w", "rl")]); yrs = B.day.year.to_numpy(); X = q["X_t250ma100"]
def pr(x, w=3000):   # percentile among bad signals of the same trailing year: causal
    out = np.full(len(x), np.nan); i = np.where(bad)[0]; t = ev[i, 0]; v = x[i]
    for d in np.unique(t): a, b = np.searchsorted(t, [d - 250, d + 1]); h = v[a:b]; h = np.sort(h[np.isfinite(h)]); k = np.where(t == d)[0]; out[i[k]] = np.searchsorted(h, v[k]) / max(len(h), 1)
    return out
o = np.argsort(ev[:, 0], kind="stable"); assert (o == np.arange(len(ev))).all()
P = {k: pr(q["R_" + k]) for k in ("resmom", "mom", "lowvol", "val", "votes")}; D = np.column_stack([P[k] for k in P] + [P["resmom"] ** 2, P["mom"] ** 2, P["val"] ** 2, P["lowvol"] ** 2] + [F[i].astype(float) for i in range(len(f))] + [B.bull[ev[:, 0]].astype(float), B.br[ev[:, 0]]]); D = np.nan_to_num(D, nan=.5)
ml = np.full(len(ev), np.nan); base = pd.Series(np.where(bad, np.clip(X[:, 2], -.5, 1.5), np.nan)).to_numpy()
for y in range(2006, 2027):
    t0 = np.searchsorted(yrs, y); tr = bad & np.isfinite(base) & (X[:, 1] < t0); te = yrs[ev[:, 0]] == y; A = D[tr]; mu = A.mean(0); sd = A.std(0) + 1e-9; A = (A - mu) / sd; t = base[tr] - base[tr].mean(); w = np.linalg.solve(A.T @ A + 500 * np.eye(A.shape[1]), A.T @ t); ml[te] = ((D[te] - mu) / sd) @ w
    if y in (2010, 2018, 2026): print(y, len(t), dict(zip(list(P) + ["r2", "m2", "v2", "l2"] + f + ["bull", "br"], (100 * w).round(1))))
R = {"resmom": P["resmom"], "ridge": ml, "res+low": P["resmom"] + P["lowvol"], "res+mom": P["resmom"] + P["mom"], "res+low+val-": P["resmom"] + P["lowvol"] - .5 * P["val"], "res+votes": P["resmom"] + .5 * P["votes"], "low": P["lowvol"]}
def show(n, r): r = r["2006":]; s = st(r); a, b, d = (st(r[x:y]) for x, y in (("2006", "2014"), ("2015", "2019"), ("2020", "2026"))); print(f"{n:30s} {s['cagr']:5.1f}% sh {s['sh']:.2f} dd {s['dd']:.0f} | {a['cagr']:.0f} {a['sh']:.2f} | {b['cagr']:.0f} {b['sh']:.2f} | {d['cagr']:.0f} {d['sh']:.2f}")
for N in (7, 10, 15):
    for k, v in R.items(): show(f"N{N} {k}", B.run(bad, "t250ma100", N, v, "bull"))
show("N10 resmom atr-size 3%", B.run(bad, "t250ma100", 10, "resmom", "bull", tv=.03)); show("N10 resmom atr-size 4%", B.run(bad, "t250ma100", 10, "resmom", "bull", tv=.04))
show("N10 resmom costs x2", B.run(bad, "t250ma100", 10, "resmom", "bull", k=2)); show("N10 ridge costs x2", B.run(bad, "t250ma100", 10, ml, "bull", k=2)); np.save(HERE / "data/idx_ml.npy", ml)
for e in ("t60tr3", "t126ma100"): show(f"N10 ridge {e}", B.run(bad, e, 10, ml, "bull"))
