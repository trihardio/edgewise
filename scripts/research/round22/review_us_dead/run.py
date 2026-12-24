"""Filing Drift, as on paper and fresh news only, plain and hedged: the paper book's table, my refit of it, and the table with the dead in, all in one simulator. usage: run.py base|refit|shares -> data/run_<part>.npz"""
from fdlib import *; part = sys.argv[1]; out = {}
def kinds(E, mode):
    e = pd.read_parquet(W / f"E_{mode}.parquet", columns=["src", "end", "snap", "old"]); k = np.select([(e.src == 1) & (e.end == 0), e.src == 1, (e.snap > 0) & (e.end > 0), e.end > 0], ["Yahoo, alive", "Yahoo, ended 2024+", "SEC + snapshot, dead", "SEC only, dead"], "SEC, alive"); m = len(E["j"]) - len(k); return np.r_[k, ["live row"] * m], np.r_[e.old.values, np.ones(m, bool)], np.r_[e.end.values > 0, np.zeros(m, bool)]
def fwd(R, E, H=21):
    """result of each event over H sessions, before costs, and over IWM"""
    L = np.zeros((T + 1, R.shape[1]), "f4"); np.cumsum(np.log1p(np.maximum(R, -.999)), 0, out=L[1:]); LI = np.r_[0, np.cumsum(np.log1p(iwm))]; i, j = E["i"], E["j"]; ok = (i >= 0) & (i + H < T); i_ = np.where(ok, i, 0); op = np.isfinite(E["eo"]); g = np.exp(L[np.minimum(i_ + H, T - 1) + 1, j] - L[i_ + 1, j]) * np.where(op, 1 / np.where(op, E["eo"], 1), 1); b = np.exp(LI[np.minimum(i_ + H, T - 1) + 1] - LI[i_ + 1]) * np.where(op, 1 / iwo[i_], 1); return np.where(ok, g - 1, np.nan), np.where(ok, g - b, np.nan)
def by_kind(R, E, mode, tag):
    k, old, dead = kinds(E, mode); r, x = fwd(R, E); y = yr[np.maximum(E["i"], 0)]
    for lab, lo, hi in (("$50-300m, all", -1, 3e8), ("$50-300m, score over .98", .98, 3e8), ("$50m-2bn, score over .97", .97, 2e9)):
        m = E["ok"] & (E["sc"] > lo) & (E["mc"] >= 5e7) & (E["mc"] < hi) & np.isfinite(x) & (y >= 2014) & (y <= 2023); c = np.clip(x, -1, 1.5); print(f"  {tag} {lab}, 2014-23, over IWM in 21 sessions:", " | ".join(f"{q} {100 * c[m & (k == q)].mean():+.1f}% (n {(m & (k == q)).sum()}, share {(m & (k == q)).sum() / m.sum():.2f})" for q in ("Yahoo, alive", "Yahoo, ended 2024+", "SEC + snapshot, dead", "SEC only, dead", "SEC, alive")))
        if hi == 3e8 and lo > 0 and mode == "new": print("     not in the lab's table before:", f"{100 * c[m & ~old].mean():+.1f}% (n {(m & ~old).sum()})")
if part == "base":
    R = panel(); E = live_rows(slice(None)); books(R, E, "paper book's table and score", out=out); books(R, E, "the same, 2x costs", cost=2., out=out); np.savez(W / "run_base.npz", **out)
if part == "refit":
    for mode in ("old", "new"):
        R = paths(mode)
        for facts in ("full", "drop"):
            if not (W / f"sc_{mode}_{facts}_42.npz").exists() or not (W / f"sc_{mode}_{facts}_10.npz").exists() or not (W / f"sc_{mode}_{facts}_21.npz").exists(): print("missing", mode, facts); continue
            E = table(mode, grand(mode, facts)); print(f"== {mode} table, facts {facts}", flush=True); by_kind(R, E, mode, ""); books(R, E, f"{mode} {facts}", out=out)
            if mode == "new":
                k, old, dead = kinds(E, mode); E2 = E | dict(ok=E["ok"] & old); books(R, E2, f"{mode} {facts}, lab's rows only", out=out); E3 = E | dict(ok=E["ok"] & ~np.char.startswith(k.astype(str), "SEC")); books(R, E3, f"{mode} {facts}, Yahoo names only", out=out)
        del R
    np.savez(W / "run_refit.npz", **out)
if part == "shares":
    facts = "drop"; R = paths("new"); E = table("new", np.load(W / f"grand9_new_{facts}.npy") if (W / f"grand9_new_{facts}.npy").exists() else grand("new", facts)); k, old, dead = kinds(E, "new"); E["age"] = age(E["j"], E["i"]); r, x = fwd(R, E); f = pd.read_csv(W / "funnel.csv").set_index("year"); y = yr[np.maximum(E["i"], 0)]; y0 = yr[np.minimum(E["a0"], T - 1)]
    band = E["ok"] & (E["mc"] >= 5e7) & (E["mc"] < 2e9); rate = ((f.dead - f.new_fill) / f.new_fill).to_dict(); print("missing dead reports per priced one", {a: round(b, 2) for a, b in rate.items()})
    d = band & dead & (y0 >= 2014); p = d & (E["sc"] > .98) & (E["mc"] < 3e8); net = r - 2 * E["hc"]; so = d & (k == "SEC only, dead"); mean = lambda m: float(np.nanmean(np.clip(net[m], -1, 1.5))); print(f"dead companies, 21 sessions after costs: picks over .98 {100 * mean(p):+.1f}% (n {p.sum()}, over IWM {100 * np.nanmean(np.clip(x[p], -1, 1.5)):+.1f}); picks with SEC prints only {100 * mean(p & so):+.1f}% (n {(p & so).sum()}); all their reports {100 * mean(d):+.1f}%; all with SEC prints only {100 * mean(so):+.1f}% (n {so.sum()})")
    def add(R, E, seed, flat=None):
        g = np.random.default_rng(seed); s = []
        for a, b in rate.items(): c = np.flatnonzero(d & (y0 == a)); s.append(g.choice(c, int(round(b * len(c)))))
        s = np.concatenate(s); s = s[E["sc"][s] > .97]; F = {q: np.r_[v, v[s]] for q, v in E.items()}; n0 = len(E["j"]); F["j"][n0:] = N + np.arange(len(s)); Rx = np.empty((T, N + len(s)), "f4"); Rx[:, :N] = R; Rx[:, N:] = R[:, E["j"][s]] if flat is None else np.expm1(np.log1p(flat) / 21)
        if flat is not None: F["eo"][n0:] = np.nan; F["hc"][n0:] = 0.
        return Rx, F, len(s)
    from collections import defaultdict
    for tag, flat in (("dead at their true share", None), ("harsh: missing ones earn the priced dead picks' average", mean(p)), ("harsher: ... the average of all dead reports", mean(d)), ("harshest: ... of dead with SEC prints only", mean(so))):
        acc = defaultdict(list)
        for seed in range(3):
            Rx, F, n = add(R, E, seed, flat); o, _, _ = books(Rx, F, tag, quiet=True); del Rx
            for q, v in o.items(): acc[q].append(v)
        print(f"-- {tag} ({n} copies over .97, 3 draws)")
        for q, v in acc.items(): s = [stats(w) for w in v]; print(f"   {q:13s} {np.mean([w['cagr'] for w in s]):.1f}% Sh {np.mean([w['sharpe'] for w in s]):.2f} (xs {np.mean([w['sx'] for w in s]):.2f}) DD {np.mean([w['dd'] for w in s]):.0f} | range {min(w['cagr'] for w in s):.1f} to {max(w['cagr'] for w in s):.1f}", flush=True); out[f"{tag}|{q}"] = np.mean(v, 0)
    books(R, E, "dead in, 2x costs", cost=2., out=out)
    g = np.random.default_rng(0); e = pd.read_parquet(W / "E_new.parquet", columns=["src", "nohs", "mc", "hsc"]); hc = E["hc"].copy(); b_ = pd.cut(e.mc, [0, 1e8, 2e8, 3e8, 1e9, np.inf], labels=False).values
    for q in range(5): u = np.flatnonzero((b_ == q) & (e.src == 0) & e.nohs); v = e.hsc.values[(b_ == q) & (e.src == 1).values]; hc[u] = g.choice(v, len(u)) + .0005
    ok = E["ok"] & (hc < .0155); books(R, E | dict(hc=hc, ok=ok), "unknown spreads drawn from living", out=out); np.savez(W / "run_shares.npz", **out)
