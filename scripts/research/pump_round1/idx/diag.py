"""Diagnostics (training signals only for any outcome; event COUNTS also for validation years): why do the I1 rules fail?
Gross forward drift from the fill open (no costs), against the same random controls the strategy checks use."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
import core
import prereg as PR
from sim import Cost, W_MAX

G = core.get_G()
out = {}
# ---- event counts by year (counts only) ------------------------------------------------------------------------
yrs = list(range(2015, 2024))
win_all = core.win_mask(G, (PR.TRAIN[0], PR.VAL[1]))


def by_year(mask):
    return {y: int((mask & (G.year == y)).sum()) for y in yrs}


app, strict = core.floor_mask(G, "app"), core.floor_mask(G, "strict")
fam = {
    "I1 ret>=8% value>=3x (app)": win_all & app & (G.ret >= .08) & (G.vmult >= 3),
    "I1 ret>=15% value>=8x (app)": win_all & app & (G.ret >= .15) & (G.vmult >= 8),
    "I1 ret>=15% value>=8x base<=30% first (strict)": win_all & strict & (G.ret >= .15) & (G.vmult >= 8) & (G.base <= .3) & ~np.r_[False, G.pump[:-1]],
    "up-locked signal day (app floor)": win_all & app & G.lock_up,
    "I2 pkm>=1.6 dd<=-30% heavy>=2 first green (app)": win_all & app & (G.ret >= .02) & (G.retp <= 0) & ~G.lock_up & ~G.lock_dn & (G.pkm >= 1.6) & (G.dd_prev <= -.3) & (G.heavy5 >= 2) & (G.vr5 >= 1.0),
    "I2 pkm>=1.6 dd<=-30% heavy>=3 first green (strict)": win_all & strict & (G.ret >= .02) & (G.retp <= 0) & ~G.lock_up & ~G.lock_dn & (G.pkm >= 1.6) & (G.dd_prev <= -.3) & (G.heavy5 >= 3) & (G.vr5 >= 1.0),
}
out["events_by_year"] = {k: by_year(m) for k, m in fam.items()}
# ---- fill statistics: signal bars whose next bar is up-locked (entry waits) / never fills ---------------------------
t = np.flatnonzero(fam["I1 ret>=8% value>=3x (app)"])
e1 = t + 1
has = e1 <= G.end[t]
e = np.where(has, G.nxt_up[np.minimum(e1, G.n - 1)], -1)
w = e - e1
out["I1 ret>=8% v>=3x fills"] = {"signals": int(len(t)), "next bar up-locked (wait>=1)": int((has & (w >= 1)).sum()),
                                  "never fills (wait>5)": int((has & ((e < 0) | (w > W_MAX))).sum())}
# ---- gross drift from the fill open, TRAINING ------------------------------------------------------------------
tr = core.win_mask(G, PR.TRAIN)
KS = [0, 1, 2, 4, 9]  # close of the fill day, +1, +2, +4, +9 sessions


def fwd(cand):
    e1 = cand + 1
    has = e1 <= G.end[cand]
    e = np.where(has, G.nxt_up[np.minimum(e1, G.n - 1)], -1)
    ok = has & (e >= 0) & ((e - e1) <= W_MAX)
    res = {}
    for k in KS:
        j = e + k
        v = ok & (j <= G.end[np.maximum(cand, 0)])
        res[k] = (v, np.where(v, G.c[np.minimum(j, G.n - 1)] / G.o[np.maximum(e, 0)] - 1, np.nan))
    return ok, e, res


pool_c = np.flatnonzero(tr & app & (G.end - np.arange(G.n) >= 1))
okp, ep, rp = fwd(pool_c)
diag = {}
for name in ("I1 ret>=8% value>=3x (app)", "I1 ret>=15% value>=8x (app)"):
    c = np.flatnonzero(fam[name] & tr)
    ok, e, r = fwd(c)
    row = {"events": int(len(c)), "filled": int(ok.sum())}
    # tick-aware round trip cost: slip in + slip out + fees
    cs = Cost()
    Eraw = G.o[e[ok]]
    row["avg round-trip cost % (slip in+out at the entry price + fees)"] = round(float(100 * (2 * cs.s(Eraw) + cs.bf + cs.sf).mean()), 2)
    row["entry price buckets <200/<500/<2000/>=2000"] = [int(((Eraw >= a) & (Eraw < b)).sum()) for a, b in [(0, 200), (200, 500), (500, 2000), (2000, 1e12)]]
    for k in KS:
        v, x = r[k]
        row[f"gross mean % after close +{k}"] = round(float(100 * np.nanmean(x[v])), 2)
        row[f"gross median % after close +{k}"] = round(float(100 * np.nanmedian(x[v])), 2)
        # random controls on the same statistic: any day same stock, same day other stock (mean of 200 draws)
        pv, px = rp[k]
        cand_ok = pool_c[pv]
        T = SimpleNamespace(sid=G.sid[c[v]], t=c[v], tday=G.day[c[v]])
        d = core.draws(G, T, None, None, "app", PR.TRAIN, pool=(cand_ok, {"ok": np.ones(len(cand_ok), bool), "r": px[pv]}))
        m = float(np.nanmean(x[v]))
        row[f"vs any-day ctrl mean % (strategy pctile)"] = row.get("vs any-day ctrl mean % (strategy pctile)", []) + [
            [k, round(100 * float(d["any"].mean()), 2), round(core.pctile(m, d["any"]), 1), round(100 * float(d["same"].mean()), 2), round(core.pctile(m, d["same"]), 1)]]
    diag[name] = row
out["gross drift training"] = diag
(core.OUT / "diag.json").write_text(json.dumps(out, indent=1, default=str))
print(json.dumps(out["events_by_year"], default=str)[:2500])
print(json.dumps(out["I1 ret>=8% v>=3x fills"]))
for k, v in diag.items():
    print(k, {a: b for a, b in v.items() if not a.startswith("vs")})
    print("   [k, anyctrl%, pctile, samectrl%, pctile]:", v["vs any-day ctrl mean % (strategy pctile)"])
