"""Reverse carry at the costs measured on OKX's books (rev_books.py): one side of both legs 37 bps in $2,000 pieces, 66 bps in $5,000 pieces, plus fees.
Wider grid with a minimum edge; OKX loan limits by account size; rolling chain, controls, final files."""
import itertools, pickle, sys, numpy as np, pandas as pd, eng as E, rev2 as R, rev4
tb = R.tb; G = list(itertools.product((1, 3, 7, 14), (5, 10), (3, 5, 10), (0, .5), (0, .005, .01)))
def grid(B, S, keys=G, **k): return {g: E.run(B, S[g[0]], tb, R.START, R.END, slots=g[1], hold=g[2], leave=g[3], buf=g[4], **k) for g in keys}
if __name__ == "__main__":
    R.okx(); q = pd.read_csv(E.D / "okx_quota.csv").set_index("coin").quota; M = rev4.open_market(); B = rev4.arrays(M); S = {a: R.sig(B, ("okx",), a) for a in (1, 3, 7, 14)}
    lim = np.stack([(E.P("spot", "o")[c] * q.get(c, 0.0)).to_numpy() for c in B["coin"]], 1).astype(np.float32) / .01; n = len(B["coin"])
    for sl in (3.7e-3, 6.6e-3):
        B["slip"] = np.full(n, sl); o = grid(B, S); x, p = R.chain(o); xs = [E.stats(v[0]["2025":], tb)["xs"] for v in o.values()]
        print(f"--- slippage {sl*1e4:.0f} bps a side, {len(o)} settings, 2025-26 over T-bills min/median/max", min(xs), round(float(np.median(xs)), 1), max(xs), "picks", p)
        if sl == 3.7e-3:
            for g, v in o.items(): print("rev5", g, list(E.stats(v[0], tb).values()), list(E.years(v[0]).values()))
        same = lambda z: pd.concat([z[k][0][str(y)] for y, k in p.items()]); ks = list(set(p.values()))
        R.line("chain", x)
        R.line("2x costs", same(grid(B, S, ks, k=2))); R.line("one day late", same(grid(B, S, ks, lag=1)))
        B["vol"] = lim
        for a in (5e3, 1e4, 2e4, 5e4, 1e5):
            z = same(grid(B, S, ks, aum=a)); R.line(f"account ${a:,.0f} with loan limits", z)
            if sl == 3.7e-3 and a == 2e4: z.to_frame("ret").to_parquet(E.D / "rev_final.parquet"); d = z["2026-12-01":]; print("December %", round(((1 + d).prod() - 1) * 100, 2)); fin = z
        B["vol"] = np.full_like(lim, np.inf)
        if sl == 3.7e-3:
            for i in range(5): R.line(f"random pairs {i}", E.run(B, S[3], tb, "2025-01-01", R.END, slots=5, hold=5, rand=i, gross=.3)[0])
            m = (1 + fin).groupby(fin.index.strftime("%Y-%m")).prod() - 1; print("months %", (m * 100).round(1).to_dict()); print("days with money at work", int((o[p[2026]][1]["2025":] > 0).sum()), "of", len(fin))
            sc = {g: (v[0] - pd.Series(tb, E.IDX).reindex(v[0].index)).mean() for g, v in o.items()}; print("for 2027:", max(sc, key=sc.get))
            X = B["ok"].copy()
            for w in (("BARD",), ("BARD", "AXS", "BERA")): B["ok"] = X & ~np.isin(B["coin"], w); R.line("without " + " ".join(w), same(grid(B, S, ks)))
            B["ok"] = X
            C = rev4.arrays(M, 1.5); C["slip"] = B["slip"]; R.line("borrow 1.5x dearer", same(grid(C, {a: R.sig(C, ("okx",), a) for a in S}, ks))); C = rev4.arrays(M, 2); C["slip"] = B["slip"]; R.line("borrow 2x dearer", same(grid(C, {a: R.sig(C, ("okx",), a) for a in S}, ks)))
