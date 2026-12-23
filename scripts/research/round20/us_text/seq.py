"""Filing stories: event B on its own, or after event A in the last 126 sessions, split by borrow fee, volatility and size. Judged NET of borrow and trading costs, each January from closed trades only.
rules(Y) -> the stories in force that year. Prints the full-sample view, the yearly choice and the books."""
from allbooks import *
CORE = ["8-K 3.02+1.01 not 2.03", "8-K 3.02", "8-K 2.01", "8-K 5.01", "8-K 3.01", "8-K 5.02", "8-K 1.01", "8-K 2.03", "8-K 4.01", "form NT", "form S-1", "form S-3", "form 424B3", "form 424B5", "form EFFECT", "form 13D", "form 13D/A", "form 144", "form S-4", "form SC TO-I", "says prefund", "says cequity", "says shortrep", "says subpoena", "says stratalt", "says namechg", "says cfoexit", "says guidecut", "says record", "8-K amended", "8-K Friday evening", "form 10-K/A", "form 10-Q/A", "form DEFA14A", "form DFAN14A", "8-K 3.03", "8-K 5.03", "8-K 1.02", "8-K 2.05", "8-K 2.06", "8-K 7.01", "8-K 2.02"]
def table(side=-1):
    e = pd.read_parquet(W / "lib_e.parquet", columns=["o", "j", "k", "ent", "y", "x63", "a63", "mc", "sd60"]).set_index("o"); F3 = fee2(); e["f2"] = F3[e.k.values, e.j.values]; dead = LAST[e.j.values] < e.ent.values + 63; e["a"] = np.where(dead, e.x63, e.a63).clip(-1, 3)
    sc = np.select([e.mc >= 2e9, e.mc >= 5e8, e.mc >= 1e8], [.0006, .0012, .0020], .0040); e["net"] = -e.a - e.f2 * .25 - 2 * sc - .001 if side < 0 else e.a - 2 * sc - .001
    t = pd.read_parquet(W / "lib_t.parquet"); t = t[t.ty.isin(CORE) | (t.since > 21)]; t["j"] = e.j.reindex(t.o.values).values; t["k"] = e.k.reindex(t.o.values).values; md = e.groupby("y").sd60.transform(lambda s: s.expanding().median().shift(1).bfill()) if False else .028; mask = {"": np.ones(len(e), bool), "lowfee": (e.f2 < .03).values, "lowfee wild": ((e.f2 < .03) & (e.sd60 > md)).values, "lowfee small": ((e.f2 < .03) & (e.mc < 1.5e9)).values}
    A = {ty: q.o.values for ty, q in t[t.since > 21].groupby("ty")}; core = {ty: q[["j", "k"]].sort_values("k") for ty, q in t[t.ty.isin(CORE)].groupby("ty")}; o2 = {}
    ej, ek = e.j, e.k
    for b in CORE:
        if b not in A: continue
        q = pd.DataFrame({"o": A[b]}); q["j"] = ej.reindex(q.o).values; q["k"] = ek.reindex(q.o).values; q = q.sort_values("k")
        for a in CORE:
            if a not in core: continue
            p = core[a].rename(columns={"k": "k0"}); m = pd.merge_asof(q, p.assign(kk=p.k0), left_on="k", right_on="kk", by="j", direction="backward", tolerance=126, allow_exact_matches=False); o2[f"{a} > {b}"] = m.o.values[m.k0.notna().values]
    A.update(o2); out = {}
    for ty, o in A.items():
        for s, mk in mask.items(): x = o[mk[o]]; out[f"{ty} | {s}"] = x
    return e, {k: v for k, v in out.items() if len(v) >= 120}
def choose(e, A, Y, tmin, mmin, nmin=120, top=None):
    c = int(np.searchsorted(days, np.datetime64(f"{Y}-01-01"))); K = e.k.values; V = e.net.values; r = []
    for ty, o in A.items():
        x = o[K[o] + 64 < c]
        if len(x) < nmin: continue
        m, s, n, d = tstat(V[x], K[x] // 5)   # clustered by week
        if m > mmin and s > tmin: r.append((s, m, n, ty))
    return sorted(r, reverse=True)[:top]
if __name__ == "__main__":
    e, A = table(); print("stories", len(A), flush=True); r = choose(e, A, 2027, 3, .015); print("whole sample:", len(r))
    for s, m, n, ty in r[:22]: q = e.loc[A[ty]]; print("%5.1f %5.2f%% n%5d %-64s" % (s, 100 * m, n, ty), " ".join("%.1f" % (100 * q.net[q.y.between(a, b)].mean()) for a, b in ((2010, 2014), (2015, 2019), (2020, 2022), (2023, 2026))))
    F3 = fee2(); Z = {}
    for tm, mm, top in ((3, .02, None), (4, .02, None), (4, .02, 10), (3, .03, 20), (4, .03, None)):
        P_ = []
        for Y in range(2014, 2027):
            r = choose(e, A, Y, tm, mm, top=top)
            if r: o = np.unique(np.concatenate([A[x[3]] for x in r])); P_.append(e.loc[o][lambda d: d.y == Y])
            if (tm, mm, top) == (4, .02, 10) and r: print(Y, len(P_[-1]), "net %.1f%%" % (100 * P_[-1].net.mean()), "; ".join(x[3].replace("8-K ", "").replace("form ", "") for x in r[:4])[:150])
        p = pd.concat(P_)
        for H_ in (42, 63):
            for lab, kw in (("", {}), ("c2", dict(cost=2., borrow=2.))): w = wants(p.j.values, p.k.values, H_); S = run(w, -1, cap=.05, fee=F3, a0=max(A0, next(t for t in range(T) if len(w[t]))), **kw); Z[f"{lab}|{tm}|{mm}|{top}|{H_}"] = pd.Series(S["ret"], S["t"]).reindex(range(T)).values; print(stats(S["ret"], S["t"], f"{lab} t{tm} m{mm} top{top} H{H_}")[0], f"| n {S['n'].mean():.0f} b {25200 * S['borrow'].mean():.1f}%", flush=True)
    np.savez(W / "seq.npz", **Z)
