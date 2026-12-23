"""Rights sale fade: is the fall of a closed-end fund after its rights prospectus more than the mechanical ex-rights drop, which a short owes back? Worst single day against the average fund taken out, same treatment for random dates of the same funds. Then a short book with borrow cost."""
from stress import *; from cef import yrs
ev = pd.read_parquet(D / "rights_ev.parquet"); ev["y"] = pd.to_datetime(ev.fd).dt.year; X = R - avg.to_numpy()[:, None]; dc = p["disc"]; rg = np.random.default_rng(1); t = lambda v: np.mean(v) / np.std(v) * len(v) ** .5
def stats(z, L=25): W_ = np.array([X[i + 2:i + 2 + L, j] for i, j in z if i + 2 + L < T]); s = W_.sum(1); return s, s - W_.min(1), W_.min(1), np.argmin(W_, 1)
a = [(i, j) for i, j in zip(ev.i, ev.j)]; s, x, w, k = stats(a); rn = [(int(rg.integers(max(260, i - 700), min(T - 40, i + 700))), j) for i, j in a for _ in range(10)]; rn = [(i, j) for i, j in rn if elig[i, j] and np.isfinite(dc[i, j])]; s0_, x0, w0, _ = stats(rn)
print("25 sessions: all %.2f%% (t %.1f) worst day %.2f%% without it %.2f%% | random dates: all %.2f%% worst day %.2f%% without it %.2f%% | difference without the worst day %.2f%% (t %.1f)" % (100 * s.mean(), t(s), 100 * w.mean(), 100 * x.mean(), 100 * s0_.mean(), 100 * w0.mean(), 100 * x0.mean(), 100 * (x.mean() - x0.mean()), (x.mean() - x0.mean()) / (x.std() / len(x) ** .5))); 
pr = np.array([dc[i - 1, j] for i, j in a]); m = np.isfinite(pr)
for n, q in (("at a premium", pr > 0), ("discount 0 to 8%", (pr <= 0) & (pr > -.08)), ("discount over 8%", pr <= -.08)): z = [b for b, f in zip(a, q & m) if f]; s1, x1, w1, _ = stats(z); print(f"  {n}: n {len(z)} all {100*s1.mean():.2f}% (t {t(s1):.1f}) without the worst day {100*x1.mean():.2f}%")
nv = p["navr"]; g = np.array([np.nansum(nv[i + 2:i + 27, j]) - np.nansum(np.nanmean(np.where(elig[i + 2:i + 27], nv[i + 2:i + 27], np.nan), 1)) for i, j in a if i + 27 < T]); print("net asset value against the average fund over the same 25 sessions %.2f%% (t %.1f)" % (100 * g.mean(), t(g)))
C = p["C"].astype("f8")
for lab, drop in (("as printed", False), ("worst day given back", True)):
    for bor in (.05, .20):
        o = np.zeros(T); act = []; n = 0
        for i, j in sorted(a):
            act = [z for z in act if z > i + 1]
            if len(act) >= 8 or i + 27 >= T: continue
            act.append(i + 26); r = -X[i + 2:i + 27, j].astype("f8"); c = C[i, j] if np.isfinite(C[i, j]) else .005; r[0] -= c + .001; r[-1] -= c + .001; r -= bor / 252
            if drop: r[np.argmax(r)] = 0
            o[i + 2:i + 27] += r / 8; n += 1
        q = pd.Series(o, ix)["2006":]; show(f"short 8 slots {lab} borrow {bor:.0%}", q); print("     trades", n, yrs(q)) if bor == .05 else None
