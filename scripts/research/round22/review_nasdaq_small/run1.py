"""Blind rebuild: 72 versions, yearly choice, luck checks. -> data/blind.npz"""
from lib import *; import duckdb, itertools, sys
F = H.parents[1] / "round19/us_factory/data"; K8 = H.parents[1] / "round20/us_text/data/k8"
e = load(); e["s"] = spread(e)
# ends that a filing explains: completion of a deal, change of control or delisting notice around the last print
z = np.load(F / "meta.npz"); ck = z["ciks"]; js = e.j[(e.end == 2)].unique(); c = duckdb.connect(); c.execute("set memory_limit='400MB'; set threads=2"); c.register("p", pd.DataFrame({"cik": ck[js], "j": js, "l": days[z["LAST"][js]]}))
u = c.execute(f"select p.j, bool_or(f.items_raw like '%2.01%' or f.items_raw like '%5.01%') deal, bool_or(f.items_raw like '%1.03%') bk from '{K8}/filings_part-*.parquet' f join p on lpad(f.cik,10,'0')=p.cik where f.filing_date::date between p.l::date-20 and p.l::date+20 group by 1").df()
deal = set(u.j[u.deal & ~u.bk]); e["unex"] = (e.end == 2) & ~e.j.isin(deal); print("companies with an unexplained end in the panel", len(js), "of them a deal by their own 8-K", len(deal)); e.to_parquet(W / "ev2.parquet")
band = (e.cap >= 4e7) & (e.cap <= 3e8) & (e.p0 >= 2) & (e.s < .015); jump = e.jump > np.log(1.05)
tr = e[band & jump].copy().reset_index(drop=True); X = features(tr); sc, w = score(tr, X); tr["sc"] = sc; print("jumps in the band", len(tr), "scored", np.isfinite(sc).sum()); print("weights 2016, 2026", w[2016].round(2), w[2026].round(2))
for h in (21, 42, 63):
    r = path_ret(tr, "e1", h); b = np.expm1(LI[np.minimum(tr.e1.values + h, T - 1) + 1] - LI[tr.e1.values + 1]); x = r - b; print("sessions", h, "excess over IWM by rank third", [round(100 * np.nanmean(x[(sc >= a) & (sc < a + 1 / 3) & (tr.e1 > 0)]), 2) for a in (0, 1 / 3, 2 / 3)], "all jumps", round(100 * np.nanmean(x), 2), "median", round(100 * np.nanmedian(x), 2))
    y = yr[tr.k.values]; print("   top half by year", [round(100 * np.nanmean(x[(sc >= .5) & (y == q)]), 1) for q in range(2013, 2027)])
grid = list(itertools.product((1.5e8, 3e8), (.05, .08), (.5, .7, .8), (20, 30), (21, 42, 63)))
def grids(tr, sc, col="e1", cm=1.0, loss=-.5, extra=True):
    a, b = [], []
    for cap, jp, rk, sl, ho in grid: r, i = book(tr, ((tr.cap <= cap) & (tr.jump > np.log(1 + jp)) & (sc > rk) & extra).values, np.nan_to_num(sc), ho, sl, col, cm, loss, d0=S0); a.append(r); b.append(hedge(r, i, cm))
    return np.array(a), np.array(b)
if __name__ == "__main__":
    A, B = grids(tr, sc); ra, ca = roll(A); rb, cb = roll(B)
    line("BLIND plain, own choice", ra); line("BLIND hedged, chosen on plain", roll(A, B2=B)[0]); line("BLIND hedged, chosen on hedged", rb)
    v = np.array([st(q[A0:])["cagr"] for q in A]); v2 = np.array([st(q[A0:])["cagr"] for q in B]); print("all 72 versions: plain", np.percentile(v, [0, 50, 100]).round(1), "hedged", np.percentile(v2, [0, 50, 100]).round(1)); print("choice 2027:", [grid[i] for i in np.argsort(-(B[:, S0:].mean(1) / B[:, S0:].std(1)))[:5]])
    line("IWM", IWM[A0:]); line("SPY", SPY[A0:]); line("bills", BILL[A0:])
    A2, B2 = grids(tr, sc, cm=2.0); line("2x costs plain", roll(A2)[0]); line("2x costs hedged", roll(B2)[0])
    np.savez(W / "blind.npz", A=A, B=B, sc=sc, ra=ra, rb=rb)
