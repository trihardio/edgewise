"""Overlooked Results at prices that can really be had: the whole grid, own choice each January, for four fills. fills.py <next|same|open> <ranking in jr.npz>
next: decided in the evening, bought in the closing auction of the next session. same: decided at 15:50 on the reaction day (the release was public before that day's open), bought in that day's closing auction. open: Yahoo's first trade, flatters."""
import sys; from final import *
def fill(kind, rank="jr1.0"):
    e, r = tables(); s = pd.read_parquet(W / "k8_tab.parquet", columns=["j", "k"]); s["s2"] = np.load(W / "jr.npz")[rank]; e = e.drop(columns="sc").merge(s.rename(columns={"s2": "sc"}), on=["j", "k"]) if rank != "jr1.0" else e; e = e[np.isfinite(e.sc)].copy()
    if kind == "next": e["io"] = False; r["io"] = False
    if kind == "same":
        ok = np.array([np.isfinite(P[k, j]) and P[k, j] > 0 for j, k in zip(e.j, e.k)]); e = e[ok].copy(); e["ent"] = e.k; e["io"] = False; e["hs"] = spread(e.j.values, e.ent.values, e.mc.values); e = e[e.hs < .015]; r["io"] = False
    return e, r
if __name__ == "__main__":
    kind, rank = sys.argv[1], sys.argv[2]; e, r = fill(kind, rank); G, I_, _ = grid(e, r); S = [st(g, a6) for g in G]; print(kind, rank, "J", len(e), "R", len(r), "all 216: worst %.1f median %.1f best %.1f, median Sharpe %.2f, median hedged Sharpe %.2f" % (min(s["cagr"] for s in S), np.median([s["cagr"] for s in S]), max(s["cagr"] for s in S), np.median([s["sh"] for s in S]), np.median([st(hedged(g, i), a6)["sh"] for g, i in zip(G, I_)])))
    x, i, c = roll(G, I_); line(f"{kind} {rank} rolling best five", x, i); line("  hedged", hedged(x, i)); y, w, _ = roll(G, I_, top=20); line("  best twenty", y, w); line("  hedged", hedged(y, w)); G2, _, _ = grid(e, r, only=set(np.concatenate(list(c.values()))), cost=2.); y2, _, _ = roll(G2, I_, ch=c); line("  2x costs", y2); line("  2x costs hedged", hedged(y2, i)); print("  chosen", {y: [GRID[z] for z in c[y]][:2] for y in (2016, 2020, 2026)}); np.savez(W / f"fill_{kind}_{rank}.npz", x=x, i=i, two=y2, G=G.astype("f4"), I=I_.astype("f4"), c=np.array([c[y] for y in range(2016, 2027)]))
