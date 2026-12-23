"""Final candidate: 'paper sellers and late filers' short, low borrow only. Types are chosen each January from closed trades of earlier years, judged net of borrow and costs on names with a borrow fee under 3%; the bar and the hold are chosen each January by the earlier returns of the book itself.
-> data/final.npz, prints every setting, the yearly choice and the chain."""
from sim2 import *
def pool(minn=100):
    e = pd.read_parquet(W / "lib_e.parquet", columns=["o", "j", "k", "ent", "y", "x63", "a63", "mc", "sd60", "m126"]).set_index("o"); F3 = fee2(); e["f2"] = F3[e.k.values, e.j.values]; dead = LAST[e.j.values] < e.ent.values + 63; e["a"] = np.where(dead, e.x63, e.a63).clip(-1, 3)
    e["net"] = -e.a - e.f2 * .25 - 2 * side_cost(e.mc.values) - .001; t = pd.read_parquet(W / "lib_t.parquet"); t = t[(t.since > 21)]; ok = e.index[e.f2 < .03]; t = t[t.o.isin(ok)]; return e, {ty: q.o.values for ty, q in t.groupby("ty") if len(q) >= minn}, F3
def rule(e, A, Y, tmin, mmin, nmin=100, sel="net"):
    c = int(np.searchsorted(days, np.datetime64(f"{Y}-01-01"))); K = e.k.values; V = e[sel].values; r = []
    for ty, o in A.items():
        x = o[K[o] + 64 < c]
        if len(x) >= nmin and (u := tstat(V[x], K[x] // 5))[0] > mmin and u[1] > tmin: r.append((round(u[1], 1), round(100 * u[0], 1), ty))
    return sorted(r, reverse=True)
SZ = dict(risk=.0008, gmax=1.)   # true 1x: never more than 100% of capital short and 100% long IWM
BARS = [(2.5, .02), (2.5, .03), (3, .02), (3, .03), (3.5, .02), (2, .03), (2, .04)]
def book(e, A, F3, bar, H, show=False, **kw):
    P_ = []
    for Y in range(2014, 2027):
        r = rule(e, A, Y, *bar)
        if r: o = np.unique(np.concatenate([A[x[2]] for x in r])); z = e.loc[o]; P_.append(z[z.y == Y])
        if show: print(Y, len(P_[-1]) if r else 0, "events | " + "; ".join(x[2].replace("8-K ", "").replace("form ", "") for x in r)[:210])
    p = pd.concat(P_); return p, sim(p.j.values, p.k.values, H, fee=F3, hedge="one", **{**SZ, **kw})
if __name__ == "__main__":
    e, A, F3 = pool(); Z = {}; print("types", len(A))
    for bar in BARS:
        for H_ in (42, 63, 84):
            p, S = book(e, A, F3, bar, H_, show=(bar == (3, .02) and H_ == 63)); C = sim(p.j.values, p.k.values, H_, fee=F3, hedge="one", cost=2., borrow=2., **SZ); Z[f"{bar[0]}|{bar[1]}|{H_}"] = S["ret"]; Z[f"c2|{bar[0]}|{bar[1]}|{H_}"] = C["ret"]
            print(stats(S["ret"], S["t"], f"{bar[0]}|{bar[1]}|{H_}")[0], f"| n {S['n'].mean():.0f} g {S['gross'].mean():.2f} b {25200 * S['borrow'].mean():.1f} c2 {stats(C['ret'], C['t'])[1]['cagr']:.1f}", flush=True)
    np.savez(W / "final.npz", **Z); t = np.arange(A0, T); ks = [k for k in Z if not k.startswith("c2")]; ch = np.zeros(len(t)); c2 = np.zeros(len(t)); nm = []
    for Y in range(2015, 2027):
        m = yr[t] == Y; past = yr[t] < Y
        if Y < 2017: ch[m] = np.mean([Z[k][m] for k in ks], 0); c2[m] = np.mean([Z["c2|" + k][m] for k in ks], 0); continue
        b = max(ks, key=lambda k: Z[k][past].mean() / Z[k][past].std()); ch[m] = Z[b][m]; c2[m] = Z["c2|" + b][m]; nm.append(f"{Y % 100}:{b}")
    print(stats(ch, t, "rolling choice")[0]); print(stats(c2, t, "rolling choice c2")[0]); print(stats(np.mean([Z[k] for k in ks], 0), t, "mean of all settings")[0]); print("; ".join(nm)); np.savez(W / "chain.npz", ch=ch, c2=c2, t=t)
