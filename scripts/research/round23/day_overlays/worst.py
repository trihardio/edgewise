"""Is a margin reading at the open safe for the whole session? Bound: every pick at its worst price of the day at the same moment, the day half at full free size and 1.5% against it (a bigger loss than any day it had), the desk and Engine A at the worse of zero and their loss of the day, small-company positions still at full weight.
Then the day half's real use from its own half-hour path. Final picks, five draws."""
from o5 import *
import auc6, o4, o2
W = world(0); R = W[0]; HL = auc6.HL; ids = o2.days
for a in ("steady", "moonshot"):
    cap, fc, fu = ACC[a]; w, m = B.plain_alloc(R, 2027, NEW, cap, fc, fu); us = (w["engineA"] * R["engineA"] + w["desk_new"] * R["desk_new"]) / m["us"]; print(a, "US money", round(m["us"], 3), "Engine A and desk share of it", round(w["engineA"] / m["us"], 2), round(w["desk_new"] / m["us"], 2))
    for src in ("own1", "own3"):
        for rate in (.5, 1.):
            f = bk(src, rate=rate); f(R, cap, fc, fu); x = o4.LAST["x"].copy(); used = o4.LAST["used"].reindex(ids, method="ffill"); x["d2"] = x.d.astype("datetime64[us]"); x = x.merge(HL.rename(columns={"d": "d2"}), on=["d2", "sym"], how="left"); up = np.where(x.side < 0, x.up, x.dn).astype(float); loss = np.where(x.side < 0, x.ws * x.up, -x.ws * x.dn); req = rate * x.ws * (1 + up)
            g = pd.DataFrame(dict(d=x.d, loss=loss, req=req, ws=x.ws * rate)).groupby("d").sum().reindex(ids).fillna(0); hedge = .3 * (x.ws * x.side).groupby(x.d).sum().abs().reindex(ids).fillna(0); mor = used + g.ws + hedge; day = ((1 - mor) / .3).clip(0, 1); E = 1 - g.loss - .015 * day + np.minimum(us.reindex(ids).fillna(0), 0); need = used + g.req + hedge + .3 * day
            k = ids >= "2022"; ex = (E - need)[k]; b = (E - (used + g.req + hedge))[k]; print(f"{a} {src} rate {rate}: equity worst {E[k].min():.2f}; free margin at the worst moment with the day half at its cap: under zero on {(ex < 0).mean() * 100:.1f}% of days, lowest {ex.min():.3f}; without the day half: under zero on {(b < 0).sum()} days, lowest {b.min():.3f}")
            day2 = ((1 - mor - .08) / .3).clip(0, 1); E2 = 1 - g.loss - .015 * day2 + np.minimum(us.reindex(ids).fillna(0), 0); e2 = (E2 - (used + g.req + hedge + .3 * day2))[k]; print(f"    with 8% of the US money kept free: under zero on {(e2 < 0).sum()} of {k.sum()} days, lowest {e2.min():.3f}; day half's mean size {day[k].mean():.2f} -> {day2[k].mean():.2f}")
z = np.load(D / "grid30.npz"); print("day half's own path:", "QQQ size by half hour, mean", np.abs(z["QQQ_pos"]).mean(0).round(2).tolist(), "days at full size at some moment", round((np.abs(z["QQQ_pos"]).max(1) > .99).mean(), 2))
