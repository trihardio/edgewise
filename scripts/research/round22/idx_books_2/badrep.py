"""Do not hold a stock whose latest quarter earned less than half of the year before, if it already traded Rp 1.5 bn a day when it filed. A yearly choice of the form from earlier years, and the same flags dealt to other liquid filers of the same week. badrep.py <table>"""
from growth import *
W[:] = np.load(ME / "data/mix/W5.npy") if (ME / "data/mix/W5.npy").exists() else W; held = W > 0
v20 = np.asarray(s.a["v20"]); vt = np.nan_to_num(np.array([v20[min(a, T - 1), j] for a, j in zip(t, jj)])); gy = e.g_ytd.to_numpy("float64"); y0 = "2020-07-01"; fam = ["leaders", "neural3", "neural10", "vote"]
def flag(val, cut, liq, who=None): return np.nan_to_num(state(np.where(vt >= liq, val, 9), 130) if who is None else dealt(val, liq, who), nan=9) < cut
def dealt(val, liq, rng):
    """each report's number goes to another company that filed within the same five sessions and traded as much"""
    k = np.flatnonzero((vt >= liq) & (t < T)); x = np.full(len(val), 9.); wk = t[k] // 5
    for w_ in np.unique(wk): q = k[wk == w_]; x[q] = rng.permutation(np.nan_to_num(val[q], nan=9))
    return state(x, 130)
FORMS = {("quarter", c, l): (g, c, l) for c in (0, -.2, -1 / 3, -.6) for l in (1e9, 1.5e9, 3e9)} | {("year to date", c, l): (gy, c, l) for c in (0, -.2, -1 / 3, -.6) for l in (1e9, 1.5e9, 3e9)}
if __name__ == "__main__":
    B = suite(None, y0, False); res = {}
    for k, a in FORMS.items():
        M = flag(*a)
        for ex in (False, True): res[k + (ex,)] = suite(M, y0, ex); d_ = diff(res[k + (ex,)], B); show(f"{k[0]} <{k[1]:+.2f} {k[2] / 1e9:.1f}bn {'sell' if ex else 'no buy'}", d_)
    print("forms better, by family:", {f: f"{np.mean([diff(A, B)[f][1] > 0 for A in res.values()]):.0%}, mean dSharpe {np.mean([diff(A, B)[f][1] for A in res.values()]):+.2f}" for f in fam})
    ch = {f: [[] for _ in B[f]] for f in fam}; p = []
    for Y in range(2022, 2027):
        sc_ = {k: np.mean([np.mean([sh(x[:str(Y - 1)]) - sh(y[:str(Y - 1)]) for x, y in zip(A[f], B[f])]) for f in fam]) for k, A in res.items()}; k = max(sc_, key=sc_.get); k = k if sc_[k] > 0 else None; p.append(k)
        for f in fam:
            for i, y in enumerate(B[f]): ch[f][i].append((res[k][f][i] if k else y)[str(Y)])
    C1 = {f: [pd.concat(x) for x in ch[f]] for f in fam}; B1 = {f: [y["2022":] for y in B[f]] for f in fam}; print("chosen", p); show("CHOSEN each January, 2022-26", diff(C1, B1))
    for Y in range(2022, 2027): show(f"   {Y}", diff({f: [x[str(Y)] for x in C1[f]] for f in fam}, {f: [x[str(Y)] for x in B1[f]] for f in fam}))
    key = ("quarter", -1 / 3, 1.5e9, True); real = diff(res[key], B); show("fixed form: half, 1.5bn, sell", real); rng = np.random.default_rng(11); z = []
    for Y in range(2020, 2027): show(f"   {Y}", diff({f: [x[str(Y)] for x in res[key][f]] for f in fam}, {f: [x[str(Y)] for x in B[f]] for f in fam}))
    for i in range(25): z.append(diff(suite(flag(g, -1 / 3, 1.5e9, rng), y0, True), B))
    for f in fam + ["mean"]:
        a = np.array([np.mean([q[x][1] for x in (fam if f == "mean" else [f])]) for q in z]); r_ = np.mean([real[x][1] for x in (fam if f == "mean" else [f])]); print(f"dealt to other filers of the week, {f}: mean {a.mean():+.2f} sd {a.std():.2f} best {a.max():+.2f}; real {r_:+.2f} beats {np.mean(a < r_):.0%}", flush=True)
    trials("badrep", len(res) + 1, "falling profit of stocks liquid at the filing, in four book families, with a yearly choice")
