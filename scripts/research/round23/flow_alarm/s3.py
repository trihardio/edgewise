"""Do real edges die in a way the alarm can see? Three crowds of real books: 42 coin facts (2020-26), 59 Gate facts (2023-26), the portfolio table's own books by market.
A fact's direction and plan (half its mean) come from its first 365 (Gate 250) days; it must have earned in them (Sharpe over 0.5). From then on the rule runs, set in advance. Compared: Sharpe on days held and on days out, and the same after shuffling the days in blocks of 21 (no real death, only luck)."""
from c import *; import rules as Q
R = pd.read_parquet(RS / "round22/portfolio/data/R.parquet"); n1 = pd.read_parquet(FB / "data/n1_facts.parquet"); gt = pd.read_parquet(FB / "data/gate_R.parquet"); rng = np.random.default_rng(3)
def one(x, L, f, k, pl=.5):
    a, b = x[:L], x[L:]; s = a.std(); m1 = pl * a.mean(); return f(b[None].astype(np.float32), m1, 0., **k)[0], b
def test(nm, S, L, need=.5, B=21, reps=20):
    S = {k: v for k, v in S.items() if len(v) > L + 200 and sh(v[:L]) > need}; out = []
    for rn, f, k in (("bayes", Q.bayes, dict(die=.2, revive=.1, out=.55, back=.4)), ("fall 1.0", Q.fall, dict(k=1.)), ("last year", Q.roll, dict(L=365, out=0., back=.5)), ("half year", Q.roll, dict(L=180, out=-.5, back=0.))):
        def score(shuffle):
            h, o, nh, no = 0., 0., 0, 0
            for x in S.values():
                b = x[L:]
                if shuffle: g = rng.integers(0, len(b), len(b) // B + 1); b = b[(g[:, None] + np.arange(B)).ravel()[:len(b)] % len(b)]
                on, y = one(np.r_[x[:L], b], L, f, k); y = y / y.std(); h += y[on].sum(); o += y[~on].sum(); nh += on.sum(); no += (~on).sum()
            return np.array([h / max(nh, 1), o / max(no, 1)]) * 365 ** .5, no / (nh + no)
        (a, sout), z = score(False), np.array([score(True)[0] for _ in range(reps)]); out.append([nm, len(S), rn, round(a[0], 2), round(a[1], 2), round(100 * sout), round(z[:, 0].mean(), 2), round(z[:, 1].mean(), 2), round(float(np.mean((z[:, 0] - z[:, 1]) >= a[0] - a[1])), 2)])
    return out
arr = lambda d, cs: {c: d[c].dropna().to_numpy() for c in cs}; bk = [c for c in R if c not in ("six",)]; import importlib; sys.path.insert(0, str(RS / "round22/portfolio")); import mix22 as M; pl = M.PL.reindex(bk)
rows = test("coin facts", arr(n1, n1.columns), 365) + test("Gate facts", arr(gt, gt.columns), 250) + sum((test("books " + p, arr(R[:"2026-11-30"], [c for c in bk if pl[c] == p]), 365) for p in ("cr", "id", "us")), [])
t = pd.DataFrame(rows, columns=["books", "n", "rule", "Sharpe_held", "Sharpe_out", "pct_out", "luck_held", "luck_out", "p_luck"]); print(t.to_string(index=False)); t.to_csv(D / "s3.csv", index=False); log([["s3 real books", f"{a.books} {a.rule}", a.Sharpe_held, f"out {a.Sharpe_out}"] for a in t.itertuples()])
# how often does an edge die? the best yearly chance of death and return for these books, by the likelihood of two levels (plan, nothing)
def like(x, L, d, rv, pl=1.):
    a, b = x[:L], x[L:]; s = pd.Series(b).rolling(60, min_periods=1).std().shift(1).fillna(a.std()).to_numpy(); s = np.maximum(s, .3 * a.std()); m = pl * a.mean(); z = np.clip(b / s, -4, 4); u = m / s; l = np.exp(u * z - u * u / 2); p = .05; ll = 0.; A, B = d / 365, rv / 365
    for t in range(len(b)): q = (1 - p) * l[t] + p; ll += np.log(q); p = p / q; p = p * (1 - B) + (1 - p) * A
    return ll
for nm, S, L in (("coin facts", arr(n1, n1.columns), 365), ("Gate facts", arr(gt, gt.columns), 250), ("books cr", arr(R[:"2026-11-30"], [c for c in bk if pl[c] == "cr"]), 365), ("books id", arr(R[:"2026-11-30"], [c for c in bk if pl[c] == "id"]), 365), ("books us", arr(R[:"2026-11-30"], [c for c in bk if pl[c] == "us"]), 365)):
    S = [v for v in S.values() if len(v) > L + 200 and sh(v[:L]) > .5]; G = {(d, r, q): sum(like(v, L, d, r, q) for v in S) for d in (.02, .1, .2, .4, .8) for r in (.02, .2) for q in (.5, 1.)}; b = max(G, key=G.get); print(nm, len(S), "best (death, return, plan share)", b, {k: round(v - G[b], 1) for k, v in G.items() if k[1:] == b[1:]}, flush=True)
