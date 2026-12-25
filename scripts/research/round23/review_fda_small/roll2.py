"""The brief's main number: each January choose part A's filter from earlier years only, among the filters the lab looked at. 5 item sets x 4 cap bands, sized by marks as in the claim; thirds after 5/10/21 sessions everywhere."""
from sim import *
import itertools
K = pd.read_parquet(U / "k8.parquet", columns=["j", "am", "et", "items"]); K = K[DRUG[K.j.values] & ~K.am]; K["k"] = clock(K.et); K = K[(K.k > 25) & (K.k < T)]; K["items"] = K["items"].fillna(""); K = K[K.et.values >= days[K.k.values - 1].astype("datetime64[m]") + np.timedelta64(960, "m")]
g = facts(K.groupby(["j", "k"]).agg(et=("et", "max"), items=("items", ",".join)).reset_index()); g = g[(g.gap <= -.1) & (g.op >= 1) & (g.p0 >= 1) & (g.dv >= 3e5) & ~(g.fee > .5) & (g.mc >= 2e7)].copy(); g["size"] = .0125 * sum((g.gap <= -x).astype(int) for x in (.1, .15, .2, .3)); I = g["items"]; H = lambda *c: I.str.contains("|".join(x.replace(".", r"\.") for x in c)); nw = H("8.01", "7.01")
IT = {"any": nw | True, "news": nw, "news no results": nw & ~H("2.02"), "clean": nw & ~H("2.02", "1.01", "3.02"), "results": H("2.02")}; CAP = {"300m": 3e8, "2bn": 2e9, "5bn": 5e9, "all": 9e99}; GAP = (.1,)
a0 = int(np.searchsorted(days, np.datetime64("2011-06-01"))); V = {}; yr = days.astype("datetime64[Y]").astype(int) + 1970; L2 = {}
for i, c, x in itertools.product(IT, CAP, GAP):
    e = g[IT[i] & (g.mc < CAP[c]) & (g.gap <= -x) & (g.k >= a0)]
    for D_, m in ((V, 1), (L2, 2)): r = run(e, mult=m, feemult=m); z_ = np.zeros(T); z_[r[2]:] = r[0]; D_[(i, c, x)] = z_
k = list(V); M = np.stack([V[q] for q in k]); M2 = np.stack([L2[q] for q in k]); np.savez(ME / "data/roll2.npz", M=M, M2=M2, k=np.array([str(q) for q in k]))
R_ = np.zeros(T); R2 = np.zeros(T); s0 = int(np.searchsorted(yr, 2014)); 
for y in range(2014, 2027): b = slice(a0, np.searchsorted(yr, y)); sh = M[:, b].mean(1) / (M[:, b].std(1) + 1e-9); w = int(sh.argmax()); u = yr == y; R_[u] = M[w, u]; R2[u] = M2[w, u]; print(y, k[w], round(100 * (np.prod(1 + M[w, u]) - 1), 1))
q = k.index(("clean", "2bn", .1)); B_ = pd.read_parquet(ME / "data/tr_w.parquet"); B_ = B_[B_.part == "B"].drop(columns=["ret", "short", "out"]); rb = [run(B_, mult=m, feemult=m) for m in (1, 2)]; zb = [np.zeros(T), np.zeros(T)]
for n in (0, 1): zb[n][rb[n][2]:] = rb[n][0]
for nm, r in (("yearly pick, A", R_), ("same at 2x costs", R2), ("mean of all 20, A", M.mean(0)), ("lab's filter, A", M[q]), ("yearly pick A + B", R_ + zb[0]), ("yearly pick A + B, 2x", R2 + zb[1]), ("lab's filter A + B", M[q] + zb[0]), ("lab's filter A + B, 2x", M2[q] + zb[1])): s = stat(r[s0:], s0); print(f"{nm:26s} {s['cagr']:.1f}% Sh {s['sharpe']:.2f} dd {s['dd']:.0f} | {s['yrs']}")
c = {q_: round(stat(M[n, s0:], s0)["cagr"], 1) for n, q_ in enumerate(k)}; print("rank of the lab's filter", sorted(c.values(), reverse=True).index(c[("clean", "2bn", .1)]) + 1, "of 20"); print(pd.Series(c).unstack().round(1).to_string())
pd.DataFrame({"date": days[s0:], "ret": (R_ + zb[0])[s0:]}).to_csv(ME / "returns_drug_news_short_corrected.csv", index=False)
