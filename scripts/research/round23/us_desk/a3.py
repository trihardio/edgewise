"""What the free money of Filing Drift + Report Day can carry: Leveraged Engine A (five weekday tranches) and Overlooked Results (repaired, hedged, as a stream), one account."""
import acct; from rdlib import *
e5 = np.load(H / "data/eng5.npz"); E = cand(); d0 = E.e0.values; ok = (E.ok & (E.yr >= 2014)).values & (d0 >= 0) & np.isfinite(E.r1.values); d = np.maximum(d0, 0); S = {k: np.nan_to_num(E[k].values) for k in "zsg"}; w = weights(d, ok, S); RD = rdarr(E, w, opening(E)); ALL = list(range(54)); Yh = {Y: (0., 0) if Y < 2016 else (1., 2) if Y < 2020 else (1., 0) if Y == 2026 else (1., 3) for Y in range(2014, 2027)}
b, u0 = run(ALL, 3, hedge=Yh, rd=RD); m = yr >= 2016; show("Filing Drift + Report Day, bills", b); print("   free share of the account: mean %.2f, 5th percentile %.2f" % ((1 - u0["inv"])[m].mean(), np.quantile((1 - u0["inv"])[m], .05))); out = dict(base=b)
for n in ("W1", "Wm", "W5"):
    acct.EW = e5[n].astype("f8")
    for x in ((.25, .5, 1.) if n != "W1" else (.25,)):
        for c in (1.,): r, v = run(ALL, 3, hedge=Yh, rd=RD, eng=x, engcap=c); show(f"+ Engine A ({n}) on {x:.2f} of what is free", r); diff(r, b); print("      Engine A held on average", v["eng"][m].mean().round(2), "Report Day money", v["rd"][v["rd"] > 0].mean().round(3), "corr of the addition with the rest", np.corrcoef((r - b)[m], b[m])[0, 1].round(2)); out[f"{n}{x}"] = r
acct.EW = e5["Wm"].astype("f8"); r, v = run(ALL, 3, hedge=Yh, eng=1.); 
q = np.load(H.parents[1] / "round22/review_nasdaq_small/data/repaired_labfacts.npz"); A0 = T - len(q["h"]) if T - len(q["h"]) == np.searchsorted(yr, 2016) else int(np.searchsorted(yr, 2016)); x = np.zeros(T); x[A0:A0 + len(q["h"])] = q["h"]; x[:A0] = TB[:A0]; show("Overlooked Results, hedged, repaired", x); print("corr with Filing Drift + Report Day", np.corrcoef(x[m], b[m])[0, 1].round(2), "with Engine A", np.corrcoef(x[m], (out["Wm1.0"] - b)[m])[0, 1].round(2))
for a in (.25, .5): r = b + a * (x - TB); show(f"+ {a} of the account in Overlooked Results (stream)", r); diff(r, b)
np.savez(H / "data/a3.npz", **out)
