"""Is there anything in the ranking once the market is taken out? Best n minus worst n members, equal weight, every start day, 0.05% a side on both legs, 0.5% a year borrow. Net spread a year, Sharpe, by era; and what QQQ plus half of it would do."""
from sim import *
import grid
ml = np.load(D / "ml.npz"); C = dict(mom=grid.MOM, wide=grid.W, text=grid.TEXT, pead=grid.PEAD, qual=grid.QUAL, wide_mom=grid.SC["wide_mom"], qmp=grid.SC["qual_mom_pead"], ridge5=rk(ml["h5_raw_l100"].astype("f8")), ridge21=rk(ml["h21_raw_l100"].astype("f8")), rev=comp(["-r5"]), sizes=comp(["lmc"]))
C["r5_wide_mom"] = C["ridge5"] + rk(grid.W) + rk(grid.MOM); C["qmp_rev"] = rk(C["qmp"]) + .5 * C["rev"]; C["cash_mom"] = rk(comp(["f_cfoa", "f_fcfa"])) + rk(grid.MOM); keep = {}
if __name__ == "__main__":
    for nm, S in C.items():
        for H, n in ((5, 15), (21, 15)):
            of = range(0, H, 1 if H == 5 else 4); L_ = run(S, n, H, keep=2 * n, offs=of, start=2013); t1 = run.turn; Sh = run(-S, n, H, keep=2 * n, offs=of, start=2013); d = (L_ - Sh - .005 / 252 - 2 * COST * 0).mean(1); d = d - 2 * 0 * COST          # each leg already paid its own costs; the short leg's cost has the wrong sign below
            c2 = 2 * COST * 2 * run.turn / 252; d = d - c2; keep[f"{nm}{H}"] = d
            o = []
            for a, b in ((2013, 2019), (2020, 2026), (2013, 2026)): x = d[slice(*span(a, b))]; o.append(f"{25200 * x.mean():5.1f} sh {x.mean() / x.std() * 252 ** .5:5.2f}")
            u = slice(*span(2013, 2026)); m = qqq + .5 * d; s = stats(m, *span(2013, 2026)); print(f"{nm:12s} H{H:2d} turn {t1:4.1f}  " + " | ".join(o) + f" | vs QQQ corr {np.corrcoef(d[u], qqq[u])[0, 1]:5.2f} | QQQ+half: sh {s['sh']:.2f} over {s['over']:.1f} t {s['t']:.1f}", flush=True)
    np.savez(D / "ls.npz", **keep); log("best 15 minus worst 15", 2 * len(C), "14 scores, weekly and monthly", "see NOTES")
