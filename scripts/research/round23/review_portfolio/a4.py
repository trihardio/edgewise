"""4. Tested accounts on the corrected series, gain at equal swings with blocks of 42 days, and what a day's shift, a missing book or a year does."""
from corr import *
R = fix(panel()); R2 = fix(panel(True), True); out = {}
def boot(d, n=4000, L=42, seed=3):
    v = d.to_numpy(); rng = np.random.default_rng(seed); k = -(-len(v) // L); i = (rng.integers(0, len(v), (n, k))[:, :, None] + np.arange(L)).reshape(n, -1)[:, :len(v)] % len(v); return np.percentile(36500 * v[i].mean(1), [5, 95])
def gain(x, b): d = x * b.std() / x.std() - b; lo, hi = boot(d); return f"{36500*d.mean():+.1f} ({lo:+.1f} to {hi:+.1f})"
def shift(Z, cols, k): Z = Z.copy(); Z[cols] = Z[cols].shift(k); return Z
s = lambda x: (lambda q: f"{q['yr']} / {q['dd']} / {q['sr']} ex best {q['exbest']} [{q['years']}]")(stats(x))
for a in ACC:
    kp = KEEP[a]; D, cut = add_day(R, CNEW, a); x = chain(D, CNEW, a, 1., kp); b = chain(R, COLD, a); xm, bm = chain(D, CNEW, a, 1., kp, reset="M"), chain(R, COLD, a, reset="M"); D2, _ = add_day(R2, CNEW, a, True, wd=R); x2, b2 = chain(D2, CNEW, a, 1., kp), chain(R2, COLD, a)
    LD, _ = add_day(R, NEW, a); lx, lb, l22 = chain(LD, NEW, a, 1., kp), chain(R, OLD, a), chain(R, O.SIX, a)
    print(f"\n== {a} (a year / worst fall / Sharpe)\n  corrected new", s(x), "\n  paid monthly ", s(xm), "\n  corrected old", s(b), "\n  2x: new", s(x2), "\n  2x: old", s(b2))
    print("  gain at equal swings: lab over its six", gain(lx, lb), "| lab over round 22 files", gain(lx, l22), "| corrected", gain(x, b), "| since 2023", gain(x["2023":], b["2023":]), "| 2026 only", gain(x["2026":], b["2026":]), "| 2x", gain(x2, b2)); print("  green", {k: v for k, v in green(xm).items()})
    f = lambda Z, M=CNEW, d=1.: s(chain(Z, M, a, d, kp)).split(" [")[0]
    us, idx, cr = ["engA_x", "desk_x", "dayh"], ["v_c", "t_c"], ["f_c", "l_c"]; print("  shifts: US a day later", f(shift(D, us, 1)), "| IDX a day earlier and US later", f(shift(shift(D, idx, -1), us, 1)), "| coins a day later", f(shift(D, cr, 1)), "| coins a day earlier", f(shift(D, cr, -1)))
    Z = D.copy(); Z["dayh"] = 0.; q = D.copy(); q["f_c"] = 0.; e = D.copy(); e["desk_x"] = .04 / 365; print("  day half 0", f(Z), "| Flow 0", f(q), "| desk at cash", f(e)); top = x.sort_values(ascending=False).index[:20]; y = x.copy(); y[top] = 0; print("  without 20 best days", stats(y)["yr"])
    w, m = wts(CNEW, 1., kp)(R.assign(dayh=0.), 2027, CNEW, *ACC[a]); d20 = pd.date_range("2020-02-20", "2020-03-23"); v = D.loc[d20]; print("  20 Feb to 23 Mar 2020 with today's weights, % of the account:", {k: round(100 * float(w[k] * ((1 + v[k].fillna(0)).prod() - 1)), 1) for k in ("v_c", "t_c", "engA_x", "desk_x", "dayh")}, "| weights", w.round(3).to_dict()); out[a] = x
W = (1 + D.loc["2022":END, CNEW + ["dayh"]]).resample("W").prod() - 1; print("\nweekly correlations since 2022\n", W.corr().round(2).to_string()); bad = W.sum(axis=1).nsmallest(24).index; print("in the 24 worst weeks", W.loc[bad].mean().mul(100).round(1).to_dict())
pd.DataFrame(out).to_parquet(ME / "corrected.parquet")
