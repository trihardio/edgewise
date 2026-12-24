"""The lab's own events and scores in my simulator; what the gap is made of; price audit of its purchases; concentration, exposure, size of orders. -> data/lab_in_mine.npz"""
from lib import *; import duckdb, itertools
LW = H.parent / "nasdaq_small/data"; F = H.parents[1] / "round19/us_factory/data"
e = pd.read_parquet(W / "ev2.parquet"); e["row"] = np.arange(len(e))
t = pd.read_parquet(LW / "k8_tab.parquet", columns=["j", "k", "ent", "mc", "p0", "day0", "i2.02"]); t["sc"] = np.load(LW / "jr.npz")["jr1.0"]; t = t[(t["i2.02"] == 1) & np.isfinite(t.sc) & (t.p0 >= 2) & (t.day0 > .03)]
hs = np.load(LW / "HS.npy", mmap_mode="r"); m = np.load(LW / "hsmed.npy"); g = np.clip((np.log10(t.mc.values) - 7) * 4, 0, 14).astype(int); a = np.array([hs[x - 1, y] for x, y in zip(t.ent, t.j)], "f8"); med = m[t.ent.values - 1, g]; t["lhs"] = np.where(np.isfinite(a), np.maximum(a, med), 1.5 * med); t = t[t.lhs < .015]
q = t.merge(e, on=["j", "k"], how="left", suffixes=("_l", "")); print("lab jumps over 3%", len(t), "found in my table", q.row.notna().sum(), "same entry day", (q.ent == q.e1).mean().round(3)); q = q[q.row.notna() & (q.e1 > 0)].copy(); q["row"] = q.row.astype(int); q["e1"] = q.e1.astype(int); q["last"] = q["last"].astype(int); q["unex"] = q.unex.astype(bool)
print("value: mine / lab", np.nanpercentile(q.cap / q.mc, [1, 5, 50, 95, 99]).round(2), "over 1.5x apart", ((q.cap / q.mc > 1.5) | (q.cap / q.mc < .67)).mean().round(3)); print("jump: mine - lab over 1 point", (np.abs(np.exp(q.jump) - np.exp(q.day0)) > .01).mean().round(3)); q["s"] = q.lhs
Gz = np.load(LW / "fill_next_jr1.0.npz"); LG = list(itertools.product((1.5e8, 3e8), (.05, .08), (.5, .7, .8), (21, 42, 63), (20, 30), (0, 6e8, 1e9))); G, I = Gz["G"].astype("f8"), Gz["I"].astype("f8"); u = [n for n, v in enumerate(LG) if v[5] == 0]
csv = pd.read_csv(H.parent / "nasdaq_small/returns_overlooked_results_hedged.csv"); csv0 = pd.read_csv(H.parent / "nasdaq_small/returns_overlooked_results.csv"); line("lab's file plain", csv0.ret.values); line("lab's file hedged", csv.ret.values)
def lhedge(r, i): return hedge(r, i)
x, ch = roll(G); xi, _ = roll(G, B2=I); full = np.r_[np.zeros(A0), x]; fi = np.r_[np.zeros(A0), xi]; h = lhedge(full, fi)[A0:]; line("lab's 216 grid, my yearly choice, my hedge", h); print("  correlation with its file", np.corrcoef(h, csv.ret.values)[0, 1].round(4), "invested", xi.mean().round(2))
gx, _ = roll(G[u]); gi, _ = roll(G[u], B2=I[u]); line("lab's grid, earnings jumps only, plain", gx); line("lab's grid, earnings jumps only, hedged", lhedge(np.r_[np.zeros(A0), gx], np.r_[np.zeros(A0), gi])[A0:])
def grids(q, sc, caps="mc", cm=1.0, loss=-.5, unex=None, col="e1", trades=False):
    a, b, tr = [], [], []
    for cap, jp, rk, ho, sl in itertools.product((1.5e8, 3e8), (.05, .08), (.5, .7, .8), (21, 42, 63), (20, 30)):
        o = book(q, ((q[caps] < cap) & (q[caps] >= 4e7) & (q.day0 > np.log(1 + jp) if caps == "cap" else (q[caps] < cap) & (q.day0 > jp)) & (sc > rk)).values, np.nan_to_num(sc), ho, sl, col, cm, loss, d0=S0, trades=True, unex=unex); a.append(o[0]); b.append(hedge(o[0], o[1], cm)); tr.append(o[2])
    return np.array(a), np.array(b), tr
def show(nm, A, B): r, c = roll(A); line(nm + " plain", r); h, _ = roll(A, B2=B); line(nm + " hedged", h); return r, h, c
s = q.sc.values; A, B, TR = grids(q, s); r1, h1, c1 = show("its events and scores, my book", A, B); print("  daily correlation plain", np.corrcoef(r1, gx)[0, 1].round(3))
show("  value corrected for splits", *grids(q, s, "cap")[:2]); show("  no unexplained end loses anything", *grids(q, s, unex=np.zeros(len(q), bool))[:2]); show("  every unexplained end loses all", *grids(q, s, loss=-1.0)[:2]); q["e2"] = np.where((q.e1 + 1 < T), q.e1 + 1, -1); show("  one session later", *grids(q, s, col="e2")[:2]); show("  2x costs", *grids(q, s, cm=2.0)[:2])
# purchases of the versions that were really in use
rows = [(c, y, i, a, b, r) for y, us in c1.items() for c in us for i, a, b, r in TR[c] if yr[a] == y]; P = pd.DataFrame(rows, columns=["v", "y", "i", "a", "b", "r"]); one = P.drop_duplicates(["i", "b"]); print("purchases", len(P), "different", len(one), "entry days", one.a.nunique(), "companies", q.j.values[one.i].size and len(set(q.j.values[one.i])), "win", (one.r > 0).mean().round(3), "mean", one.r.mean().round(4), "median", one.r.median().round(4))
one = one.assign(j=q.j.values[one.i], k=q.k.values[one.i], src=q.src.values[one.i], dv=q.dv20.values[one.i], cap=q.cap.values[one.i], unex=q.unex.values[one.i], last=q["last"].values[one.i], hs=q.s.values[one.i]); one.to_parquet(W / "bought.parquet")
print("Yahoo priced: n %d mean %.3f | SEC priced: n %d mean %.3f" % ((one.src == 1).sum(), one.r[one.src == 1].mean(), (one.src == 0).sum(), one.r[one.src == 0].mean())); print("ended while held", (one.b > one["last"]).sum(), "of them booked -50%", ((one.b > one["last"]) & one.unex).sum(), "| dollar volume a day percentiles 5 25 50", np.nanpercentile(one.dv, [5, 25, 50]).round(-3), "half-spread mean %", (100 * one.hs.mean()).round(2))
for cut in (0, 1, 5, 10, 20, 30): v = np.sort(one.r.values)[::-1]; print("without the best", cut, "mean", v[cut:].mean().round(4), end=" | ")
print(); np.savez(W / "lab_in_mine.npz", A=A, B=B, r=r1, h=h1)
# exposure of the hedged book
Xm = np.column_stack([np.ones(T - A0), IWM[A0:], SPY[A0:]])
for nm, y in (("lab hedged", csv.ret.values), ("blind hedged", np.load(W / "blind.npz")["rb"])): b, *_ = np.linalg.lstsq(Xm, y - BILL[A0:], rcond=None); res = y - BILL[A0:] - Xm @ b; se = np.sqrt(np.diag(np.linalg.inv(Xm.T @ Xm)) * res.var()); print(nm, "over bills, IWM and SPY: %.1f%% a year t %.2f, betas %.2f %.2f" % (b[0] * 25200, b[0] / se[0], b[1], b[2]))
bl = np.load(W / "blind.npz"); print("daily correlation blind with lab, plain %.2f hedged %.2f" % (np.corrcoef(bl["ra"], csv0.ret)[0, 1], np.corrcoef(bl["rb"], csv.ret)[0, 1]))
