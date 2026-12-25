"""Six-book aggressive plan (round 22's planner) with my own Flow and lean series: today's form, the gap, the netted account."""
from lib23 import *
sys.path.insert(0, str(RS / "round22/portfolio")); import mix22 as M
FB = ban(flow(), bad); LE = ban((W0["BG"] + W0["Gx"]) / 2, bad); NET = .56 * FB + .44 * LE; R0, R20 = (pd.read_parquet(M.P / f"data/{q}.parquet") for q in ("R", "R2")); need = [c for c in dict.fromkeys(M.N6)]
def ser(form, m, low):
    c = (CLOW if low else COST) * m; kw = dict(cost=c, gcost=c / m)
    if form == "today": return acct(FB, "flat", .002, c).ret, acct(LE, cost=c, start="2024-07-01").ret, None
    if form == "round 22 plan": return acct(FB, "flat", .002, c).ret, acct(LE, "band", .001, **kw, start="2024-07-01").ret, None
    a, b = acct(FB, "gap", .05, **kw).ret, acct(LE, "gap", .05, **kw, start="2024-07-01").ret
    return a, b, (acct(NET, "gap", .05, **kw, start="2024-07-01").ret if form == "one account" else None)
for low in (False, True):
    for form in ("round 22 plan", "today", "gap", "one account"):
        Z = []
        for m, r in ((1, R0), (2, R20)):
            r = r.copy(); a, b, x = ser(form, m, low); ix = r.index; a = a[:M.END]
            if x is not None: d = (x - .56 * a - .44 * b).reindex(ix).fillna(0); a, b = a.reindex(ix) + d, b.reindex(ix) + d
            r["flowc"], r["lean_two"] = a.reindex(ix), b.reindex(ix); Z.append(r)
        R, R2 = Z; T = M.plan(R); T["x2"] = (np.log1p(R.loc[:M.END, T.index]).mean() - np.log1p(R2.loc[:M.END, T.index]).mean()) * 365; Dn = M.dense(R, need); w, mm = M.alloc(R, 2027, M.N6, M.C40, 2., 1.)
        p = [M.forward(Dn, T, w, mm, 1., seed=s, N=6000) for s in (7, 8)]; q = [M.forward(Dn, T, w, mm, 1., seed=s, N=6000, drag=T.x2) for s in (7, 8)]; f = lambda v, z: round(float(np.mean([i[z] for i in v])), 1)
        print("memes .15%" if low else "memes 1%", form, "plan", f(p, "yr"), "bad fall", f(p, "dd_bad"), "| 2x costs", f(q, "yr"), f(q, "dd_bad"), "| seeds", [round(i["yr"], 1) for i in p], "history", {z: M.summ(M.chain(R, M.N6, M.C40, 2., 1.))[z] for z in ("yr", "sr", "dd")}, flush=True)
